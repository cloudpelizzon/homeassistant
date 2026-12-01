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
    bridge=hass.data['cloudpelizzon_maintenance49'];original=bridge.execute
    status=hass.data['cloudpelizzon']['core']['status_transport'];ready=status.local_ready
    async def execute(operation,args,request_id):
        return await hass.async_add_executor_job(runtime.execute,operation,args,request_id)
    def local_ready():return set(ready())|({'CP-MAINTENANCE'} if not runtime.closed else set())
    bridge.execute=execute;status.local_ready=local_ready
    hass.data['cloudpelizzon_maintenance_local803']=runtime
    def close():
        if bridge.execute is execute:bridge.execute=original
        if status.local_ready is local_ready:status.local_ready=ready
        runtime.close();hass.data.pop('cloudpelizzon_maintenance_local803',None)
    return close
