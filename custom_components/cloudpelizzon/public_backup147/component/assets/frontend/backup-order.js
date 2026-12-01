// Shared ordering for every backup list; unknown dates always follow dated entries.
const time=v=>Number.isFinite(Date.parse(v))?Date.parse(v):Number.NEGATIVE_INFINITY;
export function orderBackupCatalog(catalog){
 const points=[...(catalog.points||[])].sort((a,b)=>time(b.created_at)-time(a.created_at)||String(a.id).localeCompare(String(b.id)));
 const dates=new Map(points.map(p=>[p.id,p.created_at]));
 const copies=[...(catalog.copies||[])].sort((a,b)=>time(dates.get(b.point_id))-time(dates.get(a.point_id))||String(a.id).localeCompare(String(b.id)));
 const runs=[...(catalog.runs||[])].sort((a,b)=>time(b.started_at||b.finished_at||b.queued_at)-time(a.started_at||a.finished_at||a.queued_at));
 return {...catalog,points,copies,runs};
}
export function dailyBackupHealth(plan,now=Date.now()){
 if(plan?.native_schedule?.recurrence!=='daily')return {state:'not_daily'};
 const at=Date.parse(plan.last_completed);
 if(!Number.isFinite(at))return {state:'unknown',message:'Backup diario: nenhum sucesso confirmado pelo HA.'};
 const hours=Math.max(0,(now-at)/3600000);
 return {state:hours>36?'overdue':'current',hours,lastCompleted:plan.last_completed,
  message:hours>36?'BACKUP DIARIO ATRASADO: ultimo sucesso confirmado ha '+Math.floor(hours/24)+' dias. A agenda ativa nao comprova a execucao.':'Backup diario: ultimo sucesso confirmado pelo HA.'};
}
