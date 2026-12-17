"""Public notification scheduling/transport. All message and due-date policy is private.

Delivery is opt-in per HA; no settings or destinations are approved implicitly.
The timer drives bounded remote checks/drains, not local maintenance calculations.
"""
import asyncio
from contextlib import nullcontext
from collections.abc import Mapping
from datetime import timedelta
import functools
import re
import time
import uuid
from .notification_relay import NotificationRelay
from .bridge import CONTRACTS,detached

PREFIX='cloudpelizzon/maintenance/notifications/'
FIELDS={'enabled','services','targets','volume_entities'}

def permissions(value):
    if not isinstance(value,Mapping) or set(value)-FIELDS:
        raise ValueError('notification_delivery_permissions')
    enabled=value.get('enabled',False)
    if type(enabled) is not bool:
        raise ValueError('notification_delivery_enabled')
    services=value.get('services',[]);targets=value.get('targets',[]);volumes=value.get('volume_entities',[])
    for items in (services,targets,volumes):
        if not isinstance(items,list) or len(items)>100 or any(not isinstance(x,str) for x in items) or len(items)!=len(set(items)):
            raise ValueError('notification_delivery_list')
    if any(re.fullmatch(r'(?:notify|script)\.[a-z0-9_]+|media_player\.volume_set',x) is None for x in services):
        raise ValueError('notification_service_approval')
    if any(re.fullmatch(r'media_player\.[a-z0-9_]+',x) is None for x in targets) or not set(volumes)<=set(targets):
        raise ValueError('notification_target_approval')
    if enabled and not services:
        raise ValueError('notification_explicit_services_required')
    return {'enabled':enabled,'services':services[:],'targets':targets[:],'volume_entities':volumes[:]}

APPROVAL_STORE='cloudpelizzon_maintenance_delivery'

def reviewed_permissions(value,iid,entry_id):
    """Only an explicit, locally provisioned owner approval can enable delivery."""
    if (not isinstance(value,Mapping) or type(value.get('schema')) is not int or value.get('schema')!=1
            or value.get('approved') is not True
            or value.get('installation_id')!=iid or value.get('entry_id')!=entry_id):
        raise ValueError('notification_delivery_approval_identity')
    return permissions(value.get('permissions'))

class NotificationAdapter:
    def __init__(self,hass,bridge,execute,relay=None,*,monotonic=None,tracker=None):
        self.hass=hass;self.bridge=bridge;self.execute=execute;self.relay=relay
        self.monotonic=monotonic or time.monotonic;self.tracker=tracker
        self.closed=False;self._unsub=None;self.task=None;self.lock=asyncio.Lock()
        self.next_check=0.;self.pending=False;self.last_error=None
        self.delivery_attempts=0

    @property
    def enabled(self):return self.relay is not None and not self.closed

    async def remote(self,operation,args):
        if self.closed:raise PermissionError('notification_adapter_closed')
        result=await self.execute(operation,detached(args),uuid.uuid4().hex)
        if self.closed:raise PermissionError('notification_adapter_closed')
        return detached(result)

    async def configure_from_owner(self,settings,*,lock_held=False):
        """An admin save may update only an already approved local delivery policy."""
        from homeassistant.helpers.storage import Store
        store=Store(self.hass,1,APPROVAL_STORE,private=True)
        approved=await store.async_load()
        if not approved or approved.get('allow_ui_destination_updates') is not True:
            return
        reviewed_permissions(approved,self.iid,self.entry.entry_id)
        config=selection_permissions(self.hass,settings)
        new_approval={**approved,'permissions':config,'notification_settings':{k:settings.get(k) for k in ('quiet_start','quiet_end','alexa_notify_service')},'updated_at':time.time()}
        async with (nullcontext() if lock_held else self.lock):
            if self.relay is not None and getattr(self.relay,'_guarded_job',None) is not None:
                raise PermissionError('notification_delivery_in_progress')
            relay=await make_relay(self.hass,self.client,self.iid,self.folder,config,new_approval,settings) if config['enabled'] else None
            previous=self.relay
            if relay is not None and previous is not None:relay.local_confirmation=previous.local_confirmation
            try:await store.async_save(new_approval)
            except BaseException:
                if relay:relay.close()
                raise
            self.relay=relay;self.last_error=None
            if previous:previous.close()
        await self.async_start()

    async def state(self):
        result=await self.remote('maintenance.notifications.status',{})
        return {**result,'running':self.enabled and self._unsub is not None,
            'scheduler':'HA_remote_adapter','delivery_enabled':self.enabled,
            'adapter_error':self.last_error,'local_silence_guard':bool(self.relay and getattr(self.relay,'availability_guard',None))}

    async def drain(self):
        status=await self.state();self.pending=bool(status.get('pending'))
        jobs=set();channels={}
        for _ in range(20):
            if not self.pending or self.closed:break
            row=await self.relay.poll_once()
            self.delivery_attempts+=row.get('device_calls',0)
            if row.get('outcome')=='idle':break
            if row.get('outcome')=='success' and row.get('acknowledged') is True:
                job=row.get('job_id')
                channels.setdefault(job,[]).append(row['service'])
                if row.get('delivered') is True:jobs.add(job)
        status=await self.state();self.pending=bool(status.get('pending'))
        return jobs,channels

    async def handle(self,command,payload=None,*,admin=False):
        if command not in (PREFIX+'status',PREFIX+'test',PREFIX+'check_now'):
            raise ValueError('notification_command')
        spec=CONTRACTS[command]
        if spec['admin'] and admin is not True:raise PermissionError('admin_required')
        payload={} if payload is None else detached(payload)
        if not isinstance(payload,dict) or set(payload)-set(spec['allowed']):raise ValueError('notification_arguments')
        if command==PREFIX+'status':return await self.state()
        if not self.enabled:
            return {'allowed':False,'delivered':False,'queued':False,'processed':False,'sent':0,'channels':[],
                'result':'Entrega desabilitada neste HA. É necessária aprovação explícita dos destinos.'}
        async with self.lock:
            result=await self.bridge.handle(command,payload,admin=admin)
            if result.get('throttled'):return {**result,'channels':[]}
            jobs,channels=await self.drain()
            if command==PREFIX+'check_now':return {**result,'sent':len(jobs)}
            job=result.get('job_id')
            delivered=job is not None and job in jobs
            return {**result,'delivered':delivered,'channels':channels.get(job,[]) if delivered else [],
                'result':'acknowledged' if delivered else 'Aguardando confirmação da entrega pelo servidor.'}

    async def tick(self):
        if not self.enabled or self.lock.locked():return {'processed':False,'sent':0}
        async with self.lock:
            try:
                if self.monotonic()>=self.next_check:
                    self.next_check=self.monotonic()+300
                    await self.remote('maintenance.notifications.check',{'reason':'interval'})
                    status=await self.state();self.pending=bool(status.get('pending'))
                jobs,_=await self.drain() if self.pending else (set(),{})
                self.last_error=None
                return {'processed':True,'sent':len(jobs)}
            except asyncio.CancelledError:raise
            except Exception as error:
                self.pending=False;self.last_error=type(error).__name__
                return {'processed':False,'sent':0,'error':'cloud_denied_or_unavailable'}

    async def async_start(self):
        if not self.enabled or self._unsub is not None:return
        def on_tick(_now):
            if self.closed or (self.task is not None and not self.task.done()):return
            self.task=self.hass.async_create_task(self.tick())
        tracker=self.tracker
        if tracker is None:
            from homeassistant.core import callback
            from homeassistant.helpers.event import async_track_time_interval
            on_tick=callback(on_tick);tracker=async_track_time_interval
        self._unsub=tracker(self.hass,on_tick,timedelta(seconds=5))

    def close(self):
        if self.closed:return
        self.closed=True
        if self._unsub:self._unsub();self._unsub=None
        if self.relay:self.relay.close()
        if self.task is not None and not self.task.done():self.task.cancel()

    async def async_stop(self):
        self.close()
        if self.task is not None and self.task is not asyncio.current_task():
            await asyncio.gather(self.task,return_exceptions=True)

def selection_permissions(hass,settings):
    if not isinstance(settings,Mapping):raise ValueError('invalid_notification_settings')
    services=[];targets=[]
    if settings.get('prefer_existing_dispatcher',True):
        service=settings.get('existing_dispatcher','script.notificar_alexa_ou_celular')
        domain,name=service.split('.',1)
        if domain!='script' or not hass.services.has_service(domain,name):raise ValueError('dispatcher_unavailable')
        services=[service]
    else:
        for name in settings.get('mobile_services',[]):
            name=str(name).removeprefix('notify.')
            if not hass.services.has_service('notify',name):raise ValueError('mobile_service_unavailable')
            services.append('notify.'+name)
        if settings.get('alexa_enabled',False) and settings.get('alexa_targets'):
            name=str(settings.get('alexa_notify_service','alexa_media')).removeprefix('notify.')
            if not hass.services.has_service('notify',name):raise ValueError('alexa_service_unavailable')
            targets=list(dict.fromkeys(settings['alexa_targets']))
            if any(not isinstance(x,str) or not x.startswith('media_player.') or hass.states.get(x) is None for x in targets):raise ValueError('alexa_target_unavailable')
            services.extend(['notify.'+name,'media_player.volume_set'])
    return permissions({'enabled':bool(services),'services':list(dict.fromkeys(services)),'targets':targets,'volume_entities':targets[:]})

async def make_relay(hass,client,iid,folder,config,approved,settings):
    relay=await hass.async_add_executor_job(functools.partial(NotificationRelay.from_client,hass,client,iid,folder/'notification_delivery56.sqlite3',
        approved_services=config['services'],approved_targets=config['targets'],volume_entities=config['volume_entities']))
    policy=approved.get('silence_guard') if isinstance(approved,dict) else None
    if policy is not None and config['targets']:
        from .delivery_guard import QuietGuard
        try:relay.availability_guard=QuietGuard(hass,policy,settings)
        except BaseException:
            relay.close();raise
    return relay

async def create(hass,entry,iid,client,folder,bridge):
    options=entry.options
    if not isinstance(options,Mapping):raise ValueError('notification_entry_options')
    config=permissions(options.get('maintenance_delivery',{}))
    from homeassistant.helpers.storage import Store
    approval_error=None
    try:
        approved=await Store(hass,1,APPROVAL_STORE,private=True).async_load()
    except Exception:
        approved=None;config=permissions({});approval_error='local_delivery_approval_unavailable'
    if approved is not None:
        try:
            config=reviewed_permissions(approved,iid,entry.entry_id)
        except (ValueError,TypeError):
            # A broken approval must disable delivery without taking the Core offline.
            config=permissions({});approval_error='local_delivery_approval_invalid'
    async def execute(operation,args,rid):
        return await hass.async_add_executor_job(functools.partial(client.execute,'CP-MAINTENANCE',operation,args,request_id=rid))
    relay=None
    if config['enabled']:
        settings=approved.get('notification_settings',{}) if isinstance(approved,dict) else {}
        try:relay=await make_relay(hass,client,iid,folder,config,approved,settings)
        except (ValueError,TypeError):
            relay=None;approval_error='local_delivery_guard_invalid'
    adapter=NotificationAdapter(hass,bridge,execute,relay)
    adapter.entry=entry;adapter.iid=iid;adapter.client=client;adapter.folder=folder
    if approval_error:adapter.last_error=approval_error
    return adapter
