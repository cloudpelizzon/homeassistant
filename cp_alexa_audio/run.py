"""Supervisor options consumed locally; never log or export the service key."""
import ipaddress,json,os,subprocess
from pathlib import Path
from aiohttp import web
from audio_agent18 import application,merge_channels
options=json.loads(Path('/data/options.json').read_bytes())
assert len(options['key'])>=40 and 1<=len(options['installation_id'])<=200
assert ipaddress.ip_address(options['ma_host']).is_private
store=Path('/data/channels.json')
rows=[]
if store.exists():
    assert not store.is_symlink() and store.stat().st_size<=8192
    data=json.loads(store.read_bytes());assert data['schema']==1
    if data['channels']:rows=merge_channels([],data['channels'])
# Only own private state; no HA configuration, host devices or Docker socket.
if not store.exists():
    fd=os.open(store,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:json.dump({'schema':1,'channels':[]},f)
os.chown('/data',10001,10001);os.chown(store,10001,10001)
os.setgid(10001);os.setuid(10001)
config={'schema':'cp.audio.agent11.v1','bootstrap':True,'key':options['key'],
        'bind':'0.0.0.0','ma_host':options['ma_host'],'channels':rows,'channel_store':str(store)}
web.run_app(application(config),host=config['bind'],port=8886,access_log=None,print=None)
