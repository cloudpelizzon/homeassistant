"""Private PCM-to-MP3 agent. No sound devices, account tokens or public listener.

Only provisioned Squeezelite MACs are accepted. An explicit arm creates a
bounded prebuffer before MA starts the exact queue. No stream is restored.
"""
import asyncio
from array import array
import contextlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import time
from pathlib import Path

RATE = 44100
FRAME_BYTES = 4
CHUNK = 4096
MAX_BUFFER = 1024 * 1024
ID = re.compile(r"[a-f0-9]{24}")
SESSION = re.compile(r"[A-Za-z0-9_-]{32}")


def validate_config(config):
    if config.get('schema') != 'cp.audio.agent11.v1':
        raise ValueError('schema')
    if len(config.get('key', '')) < 40:
        raise ValueError('strong_service_key_required')
    for field in ('bind', 'ma_host'):
        if not ipaddress.ip_address(config[field]).is_private:
            raise ValueError('private_address_required')
    channels = config['channels']
    if not (0 if config.get('bootstrap') is True else 1) <= len(channels) <= 16:
        raise ValueError('channel_limit')
    seen = set()
    for row in channels:
        if not ID.fullmatch(row['id']) or not re.fullmatch(r'02(?::[a-f0-9]{2}){5}', row['mac']):
            raise ValueError('channel_identity')
        if row['id'] in seen or row['mac'] in seen:
            raise ValueError('duplicate_channel')
        if not re.fullmatch(r'media_player\.[a-z0-9_]+', row['echo_entity']):
            raise ValueError('physical_entity_required')
        seen.update((row['id'], row['mac']))
    return config


class Session:
    def __init__(self, process, *, clock=time.monotonic):
        self.id = secrets.token_urlsafe(24)
        self.process = process
        self.clock = clock
        self.created = clock()
        self.queue = asyncio.Queue(maxsize=256)
        self.bytes = 0
        self.connected = False
        self.finished = False
        self.error = None
        self.pcm_bytes = 0
        self.nonzero_samples = 0
        self.peak = 0
        self.last_nonzero_at = None
        self.encoded_bytes = 0
        self.sent_bytes = 0
        self._sample_tail = b''

    def observe_pcm(self, data):
        # Keep only counters and at most one incomplete sample, never audio.
        self.pcm_bytes += len(data)
        value = self._sample_tail + data
        length = len(value) // 2 * 2
        self._sample_tail = value[length:]
        samples = array('h')
        samples.frombytes(value[:length])
        if __import__('sys').byteorder != 'little':
            samples.byteswap()
        nonzero = sum(sample != 0 for sample in samples)
        self.nonzero_samples += nonzero
        if nonzero:
            self.last_nonzero_at = self.clock()
            self.peak = max(self.peak, max(abs(sample) for sample in samples))

    def diagnostics(self):
        return {'elapsed_seconds': round(self.clock() - self.created, 3),
                'pcm_audio_seconds': round(self.pcm_bytes / (RATE * FRAME_BYTES), 3),
                'pcm_bytes': self.pcm_bytes, 'nonzero_samples': self.nonzero_samples,
                'peak': self.peak, 'seconds_since_nonzero':
                None if self.last_nonzero_at is None else round(self.clock() - self.last_nonzero_at, 2),
                'encoded_bytes': self.encoded_bytes, 'sent_bytes': self.sent_bytes,
                'buffered_bytes': self.bytes, 'finished': self.finished, 'error': self.error}

    def offer(self, data):
        if self.finished:
            return False
        if self.bytes + len(data) > MAX_BUFFER or self.queue.full():
            self.error = 'consumer_too_slow'
            self.finished = True
            return False
        self.bytes += len(data)
        self.queue.put_nowait(data)
        return True

    async def read(self):
        if self.finished and self.queue.empty():
            return b''
        try:
            data = await asyncio.wait_for(self.queue.get(), timeout=5)
        except TimeoutError:
            return b'' if self.finished else None
        self.bytes -= len(data)
        return data

    def claim(self):
        if self.connected or self.finished or self.clock() - self.created > 45:
            raise PermissionError('expired_or_used_stream')
        self.connected = True


class Channel:
    def __init__(self, row, config):
        self.row = row
        self.config = config
        self.player = None
        self.session = None
        self.tasks = set()
        self.lock = asyncio.Lock()

    def task(self, coroutine):
        task = asyncio.create_task(coroutine)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    async def start(self):
        self.player = await asyncio.create_subprocess_exec(
            'squeezelite', '-s', self.config['ma_host'] + ':3483',
            '-m', self.row['mac'], '-n', 'CP-ALEXA ' + self.row['id'],
            '-o', '-', '-a', '16', '-r', str(RATE) + '-' + str(RATE), '-C', '1',
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        )
        self.task(self.pcm())

    async def pcm(self):
        # Stdout can emit silence without a hardware clock. Pace every frame.
        deadline = time.monotonic()
        while True:
            data = await self.player.stdout.read(CHUNK)
            if not data:
                if self.session:
                    self.session.finished = True
                    self.session.error = 'player_disconnected'
                return
            session = self.session
            if session and not session.finished:
                if (not session.connected and time.monotonic() - session.created > 45) or time.monotonic() - session.created > 7200:
                    session.finished = True
                    await self.kill(session.process)
                else:
                    try:
                        session.observe_pcm(data)
                        session.process.stdin.write(data)
                        await session.process.stdin.drain()
                    except (BrokenPipeError, ConnectionResetError):
                        session.finished = True
            # Pace against an absolute sample clock. Processing time must not
            # lengthen each audio frame and drain the receiver prebuffer.
            deadline += len(data) / (RATE * FRAME_BYTES)
            now = time.monotonic()
            if deadline < now - 0.25:
                deadline = now  # Do not burst stale PCM after a source stall.
            delay = deadline - now
            if delay > 0:
                await asyncio.sleep(delay)

    async def arm(self):
        async with self.lock:
            await self.stop_session()
            if not self.player or self.player.returncode is not None:
                raise RuntimeError('virtual_player_unavailable')
            process = await asyncio.create_subprocess_exec(
                'ffmpeg', '-hide_banner', '-loglevel', 'error', '-threads', '1',
                '-probesize', '32', '-analyzeduration', '0',
                '-f', 's16le', '-ar', str(RATE), '-ac', '2', '-i', 'pipe:0',
                '-vn', '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', str(RATE),
                '-write_xing', '0', '-id3v2_version', '0', '-flush_packets', '1',
                '-f', 'mp3', 'pipe:1', stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
            )
            session = self.session = Session(process)
            self.task(self.encoded(session))
            return {'session': session.id, 'path': '/flow/' + self.row['id'] + '/' + session.id + '.mp3'}

    async def encoded(self, session):
        try:
            while not session.finished:
                data = await session.process.stdout.read(CHUNK)
                session.encoded_bytes += len(data)
                if not data or not session.offer(data):
                    break
        finally:
            session.finished = True
            await self.kill(session.process)

    @staticmethod
    async def kill(process):
        if process and process.returncode is None:
            with contextlib.suppress(ProcessLookupError):
                process.terminate()
            try:
                await asyncio.wait_for(process.wait(), 3)
            except TimeoutError:
                with contextlib.suppress(ProcessLookupError):
                    process.kill()
                await process.wait()

    async def stop_session(self):
        if self.session:
            self.session.finished = True
            await self.kill(self.session.process)
            self.session = None

    async def close(self):
        await self.stop_session()
        await self.kill(self.player)
        tasks = list(self.tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


def application(config):
    from aiohttp import web

    config = validate_config(config)
    channels = {r['id']: Channel(r, config) for r in config['channels']}

    @web.middleware
    async def auth(request, handler):
        try:
            allowed = ipaddress.ip_address(request.remote).is_private
        except ValueError:
            allowed = False
        if not allowed or not hmac.compare_digest(request.headers.get('Authorization', ''), 'Bearer ' + config['key']):
            return web.Response(status=403)
        return await handler(request)

    app = web.Application(middlewares=[auth], client_max_size=8192)
    app['cp_channels'] = channels
    registration_lock = asyncio.Lock()

    async def status(request):
        return web.json_response({'schema': config['schema'], 'supports_registration': bool(config.get('channel_store')), 'channels': [
            {**c.row, 'available': bool(c.player and c.player.returncode is None),
             'armed': bool(c.session and not c.session.finished),
             'streaming': bool(c.session and c.session.connected and not c.session.finished),
             'diagnostics': c.session.diagnostics() if c.session else None}
            for c in channels.values()]})

    async def register(request):
        # Add only: an existing active channel is never replaced or stopped.
        if not config.get('channel_store'):
            raise web.HTTPServiceUnavailable()
        body = await request.json()
        if not isinstance(body, dict) or set(body) != {'channels'}:
            raise web.HTTPBadRequest()
        async with registration_lock:
            try:
                desired = merge_channels([c.row for c in channels.values()], body['channels'])
            except (ValueError, TypeError, KeyError):
                raise web.HTTPBadRequest() from None
            additions = [r for r in desired if r['id'] not in channels]
            created = []
            try:
                for row in additions:
                    channel = Channel(row, config)
                    created.append(channel)
                    await channel.start()
                    if channel.player.returncode is not None:
                        raise RuntimeError('channel_start_failed')
                if additions:
                    await asyncio.to_thread(save_channels, config['channel_store'], desired)
                channels.update({c.row['id']: c for c in created})
            except BaseException:
                await asyncio.gather(*(c.close() for c in created))
                raise
            return web.json_response({'registered': True, 'channels': desired,
                                      'added': len(additions), 'music_started': False})

    async def arm(request):
        channel = channels.get(request.match_info['channel'])
        if channel is None:
            raise web.HTTPNotFound()
        try:
            return web.json_response(await channel.arm())
        except RuntimeError:
            raise web.HTTPServiceUnavailable() from None

    async def stop(request):
        channel = channels.get(request.match_info['channel'])
        if channel is None:
            raise web.HTTPNotFound()
        await channel.stop_session()
        return web.json_response({'stopped': True})

    async def stream(request):
        channel = channels.get(request.match_info['channel'])
        session = channel.session if channel else None
        if not session or request.match_info['session'] != session.id or session.finished:
            raise web.HTTPNotFound()
        if request.headers.get('Range') not in (None, 'bytes=0-'):
            raise web.HTTPRequestRangeNotSatisfiable()
        headers = {'Content-Type': 'audio/mpeg', 'Cache-Control': 'no-store', 'Accept-Ranges': 'none'}
        if request.method == 'HEAD':
            return web.Response(headers=headers)
        try:
            session.claim()
        except PermissionError:
            raise web.HTTPConflict() from None
        response = web.StreamResponse(headers=headers)
        await response.prepare(request)
        try:
            while True:
                data = await session.read()
                if data == b'':
                    break
                if data:
                    await response.write(data)
                    session.sent_bytes += len(data)
        except (ConnectionResetError, asyncio.CancelledError):
            raise
        finally:
            session.finished = True
            await channel.kill(session.process)
        return response

    async def startup(app):
        for channel in channels.values():
            await channel.start()

    async def cleanup(app):
        await asyncio.gather(*(c.close() for c in channels.values()))

    app.router.add_get('/status', status)
    app.router.add_post('/channels/register', register)
    app.router.add_post('/channels/{channel}/arm', arm)
    app.router.add_post('/channels/{channel}/stop', stop)
    app.router.add_get('/flow/{channel}/{session}.mp3', stream)
    app.on_startup.append(startup)
    app.on_cleanup.append(cleanup)
    return app


def merge_channels(existing, incoming):
    if not isinstance(incoming,list) or not 1 <= len(incoming) <= 16:
        raise ValueError('bounded_channels_required')
    rows = {r['id']:dict(r) for r in existing}
    for row in incoming:
        if not isinstance(row,dict) or set(row) != {'id','mac','echo_entity'}:
            raise ValueError('channel_fields')
        if row['id'] in rows and rows[row['id']] != row:
            raise ValueError('existing_channel_preserved')
        rows[row['id']] = dict(row)
    result = list(rows.values())
    # Reuse full validation; reject duplicate Echo ids as well as MACs.
    validate_config({'schema':'cp.audio.agent11.v1','key':'x'*50,
                     'bind':'127.0.0.1','ma_host':'127.0.0.1','channels':result})
    if len({r['echo_entity'] for r in result}) != len(result):
        raise ValueError('duplicate_echo')
    return result


def save_channels(filename, rows):
    import tempfile
    path = Path(filename)
    if not path.is_absolute() or path.is_symlink() or not path.parent.is_dir():
        raise PermissionError('private_channel_store_required')
    descriptor, temporary = tempfile.mkstemp(prefix='.channels-', dir=path.parent)
    try:
        with os.fdopen(descriptor,'w',encoding='utf-8') as f:
            os.chmod(temporary,0o600)
            json.dump({'schema':1,'channels':rows},f)
            f.flush();os.fsync(f.fileno())
        os.replace(temporary,path)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)


if __name__ == '__main__':
    from aiohttp import web

    config = json.loads(Path(os.environ.get('CP_AUDIO_CONFIG', '/run/cp-audio/config.json')).read_bytes())
    if os.environ.get('CP_AUDIO_CHANNEL_STORE'):
        config['channel_store']=os.environ['CP_AUDIO_CHANNEL_STORE']
    store = config.get('channel_store')
    if store and Path(store).exists():
        path=Path(store)
        if path.is_symlink() or path.stat().st_size>8192:raise PermissionError('private_channel_store_required')
        stored=json.loads(path.read_bytes());assert stored['schema']==1
        if stored['channels']:config['channels']=merge_channels(config['channels'],stored['channels'])
    web.run_app(application(config), host=config['bind'], port=8886, access_log=None, print=None)
