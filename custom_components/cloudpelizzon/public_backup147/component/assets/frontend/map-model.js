import {orderBackupCatalog} from './backup-order.js?v=0.6.0';
// Pure graph model: catalog relationships do not establish a physical transfer order.
export function createMapModel(catalog, filter='all') {
 catalog=orderBackupCatalog(catalog);
 const plans=(catalog.plans||[]).filter(p=>filter==='all'||p.id===filter);
 const planIds=new Set(plans.map(p=>p.id));
 const points=(catalog.points||[]).filter(p=>planIds.has(p.plan_id));
 const pointMap=new Map(points.map(p=>[p.id,p]));
 const copies=(catalog.copies||[]).filter(c=>pointMap.has(c.point_id));
 const destinations=(catalog.destinations||[]).filter(d=>filter==='all'||copies.some(c=>c.destination_id===d.id)||
   (catalog.policies||[]).some(p=>p.plan_id===filter&&p.destination_id===d.id)||
   plans.some(p=>p.environment_id===d.environment_id));
 const nodes=plans.map(p=>({key:'plan:'+p.id,kind:'plan',record:p,name:p.owner==='HA/Supervisor'&&p.mode==='observed'?'Home Assistant':p.name,points:points.filter(x=>x.plan_id===p.id),
   copies:copies.filter(c=>pointMap.get(c.point_id).plan_id===p.id)}));
 for(const d of destinations) {
  const own=copies.filter(c=>c.destination_id===d.id);
  const known=own.filter(c=>Number.isFinite(c.stored_bytes)&&c.stored_bytes>=0);
  const policies=(catalog.policies||[]).filter(p=>p.destination_id===d.id&&planIds.has(p.plan_id));
  nodes.push({key:'dest:'+d.id,kind:'destination',record:d,name:d.display_name||d.name,copies:own,
    storedBytes:known.length?known.reduce((s,c)=>s+c.stored_bytes,0):d.provider==='homeassistant_native'&&!d.native_error&&own.length===0?0:null,
    unknownSizes:own.length-known.length,policies,
    lane:d.device_kind==='cloud'?'cloud':d.locality==='external'?'external':['google_drive','cloud'].includes(d.source_field)?'cloud':d.source_field==='local'?'ha-storage':'storage',
    verified:own.filter(c=>c.integrity==='passed').length});
 }
 const nodeKeys=new Set(nodes.map(n=>n.key));
 const edges=[];
 // Edges here express only source/destination catalog association, not direct transfer.
 for(const p of plans)for(const d of destinations){
  const group=copies.filter(c=>c.destination_id===d.id&&pointMap.get(c.point_id).plan_id===p.id);
  if(group.length)edges.push({id:'association:'+p.id+':'+d.id,from:'plan:'+p.id,to:'dest:'+d.id,
    evidence:'catalog',count:group.length,copyIds:group.map(c=>c.id),label:'Associação de catálogo; percurso físico não confirmado'});
 }
 // Explicitly configured/observed route edges may include intermediate nodes.
 for(const route of (catalog.routes||[]).filter(r=>planIds.has(r.plan_id))){
  const keys=new Map();
  for(const n of route.nodes){
   let key=n.destination_id?'dest:'+n.destination_id:!route.edges.some(e=>e.to===n.id)?'plan:'+route.plan_id:'waypoint:'+route.id+':'+n.id;
   if(!nodeKeys.has(key)){nodes.push({key,kind:'waypoint',record:n,name:n.label||n.id,copies:[],lane:'storage'});nodeKeys.add(key);}
   keys.set(n.id,key);
  }
  for(const edge of route.edges)edges.push({id:'route:'+route.id+':'+edge.from+':'+edge.to,from:keys.get(edge.from),to:keys.get(edge.to),
    evidence:route.evidence==='observed'?'observed':'configured',count:1,copyIds:[],label:route.name});
 }
 const selectedNodes=(selected)=>{
  const connected=new Set([selected]);
  let changed=true;
  while(changed){changed=false;for(const edge of edges){if(connected.has(edge.from)||connected.has(edge.to)){
    // A selected destination highlights its origins, not unrelated destinations.
    if(selected?.startsWith('dest:')&&edge.to!==selected&&!connected.has(edge.to))continue;
    for(const key of [edge.from,edge.to])if(!connected.has(key)){connected.add(key);changed=true;}
  }}}
  return connected;
 };
 return {plans,points,copies,destinations,nodes,edges,selectedNodes,
   measuredBytes:copies.some(c=>Number.isFinite(c.stored_bytes))?copies.reduce((s,c)=>s+(c.stored_bytes||0),0):null,
   unknownSizes:copies.filter(c=>c.stored_bytes==null).length,
   unconfirmedDestinations:destinations.filter(d=>!copies.some(c=>c.destination_id===d.id)).length};
}

export function retentionLabel(policies) {
 if(!policies?.length)return 'Retenção não coletada';
 return policies.map(p=>{
  const parts=[['keep_last','últimos'],['keep_daily','diários'],['keep_weekly','semanais'],['keep_monthly','mensais']]
    .filter(([key])=>p[key]>0).map(([key,label])=>p[key]+' '+label);
  return (p.owner==='observed'?'Observada: ':'Proposta: ')+parts.join(' · ');
 }).join(' / ');
}
