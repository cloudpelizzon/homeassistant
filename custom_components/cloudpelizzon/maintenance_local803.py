"""Attach an explicitly provisioned signed Maintenance engine to its original HA port."""
import json
from pathlib import Path
from functools import partial
from .compiled_runtime627 import Runtime
from .compiled_release628 import PUBLIC_KEY

async def attach(hass, context):
    root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
    plan_path=root/'maintenance-local803.json'
    if not plan_path.is_file():return lambda:None
    def load():
        plan=json.loads(plan_path.read_bytes())
        if plan['core_id']!=context['core_id'] or plan['installation_id']!=context['trial_id']:
            raise PermissionError('maintenance_local_identity')
        database=Path(plan['database'])
        if not database.resolve().is_relative_to(Path(hass.config.path('.storage')).resolve()) or not database.is_file():
            raise PermissionError('maintenance_original_database_required')
        row=json.loads((root/'installed627.json').read_bytes())['modules']['CP-MAINTENANCE']
        if row['public_key']!=PUBLIC_KEY:raise PermissionError('maintenance_issuer_pin')
        return Runtime(row['folder'],sku='CP-MAINTENANCE',public_key=PUBLIC_KEY,state_root=root,
                       iid=context['trial_id'],core_id=context['core_id'],database=database,
                       timezone_name=hass.config.time_zone)
    runtime=await hass.async_add_executor_job(load)
    try:
        state=hass.data['cloudpelizzon']['maintenance']
        controllers=[state['remote_controller']] if 'remote_controller' in state else [v['remote_controller'] for v in state.values() if isinstance(v,dict) and 'remote_controller' in v]
        if len(controllers)!=1 or controllers[0].iid!=runtime.iid:
            raise PermissionError('matching_native_maintenance_controller_required')
        controller=controllers[0]
        client=controller.client;original=client.execute
        relay=getattr(getattr(controller,'notifications',None),'relay',None)
        previous_confirmation=getattr(relay,'local_confirmation',None)
        async def local_confirmation(iid,args,rid,result):
            import hashlib
            from .offline_authorization627 import canonical
            if (runtime.closed or iid!=runtime.iid or args.get('stage')!='confirm'
                    or args.get('receipt_version')!=1 or not isinstance(result,dict)
                    or set(result)!={'confirmed','command'} or result.get('confirmed') is not True
                    or canonical(result.get('command'))!=canonical(args.get('command'))):
                raise PermissionError('maintenance_local_effect_binding')
            operation='maintenance.notifications.dispatch'
            claims=await hass.async_add_executor_job(runtime.gate.authorize,iid,operation,args,rid)
            expected=hashlib.sha256(canonical({'args':args,'request_id':rid})).hexdigest()
            if claims.get('args_sha256')!=expected:
                raise PermissionError('maintenance_local_effect_digest')
            return claims
        if relay is not None:relay.local_confirmation=local_confirmation
        status=hass.data['cloudpelizzon']['core']['status_transport'];ready=status.local_ready
        def execute(requested,operation,args=None,request_id=None):
            if requested=='CP-MAINTENANCE':return runtime.execute(operation,args or {},request_id)
            return original(requested,operation,args,request_id=request_id)
        def local_ready():return set(ready())|({'CP-MAINTENANCE'} if not runtime.closed else set())
        client.execute=execute;status.local_ready=local_ready
        hass.data['cloudpelizzon_maintenance_local803']=runtime
        def close():
            if relay is not None and relay.local_confirmation is local_confirmation:relay.local_confirmation=previous_confirmation
            if client.execute is execute:client.execute=original
            if status.local_ready is local_ready:status.local_ready=ready
            runtime.close();hass.data.pop('cloudpelizzon_maintenance_local803',None)
        return close
    except BaseException:
        runtime.close();raise
