import {orderBackupCatalog} from './backup-order.js?v=0.14.7';

export function destinationKind(d){
 if(d.source_field==='local'||d.device_kind==='local')return 'local';
 if(d.device_kind==='pbs'||/pbs|proxmox/i.test(d.display_name||d.name))return 'pbs';
 if(d.device_kind==='cloud'||['google_drive','cloud'].includes(d.source_field))return 'cloud';
 return 'nas';
}
// Legacy provider names become readable labels only; native IDs/paths stay intact.
export function destinationPresentation(d){
 const label=d.display_name||(d.source_field==='local'?'HA local':d.name==='cloud'?'Home Assistant Cloud':d.name);
 const name=String(label||'').trim().toLowerCase();
 if(name==='backuphomeassistant')return {label:'TrueNAS',color:'#a48bf3'};
 if(name==='bkphomeassistant')return {label:'Proxmox',color:'#f28c45'};
 return {label};
}
export const COLORS={local:'#36c5ae',pbs:'#56a5f5',nas:'#a48bf3',cloud:'#efb94f'};
export function consoleModel(input){
 const c=orderBackupCatalog(input);const pointById=new Map(c.points.map(p=>[p.id,p]));
 const destinations=c.destinations.map(d=>{
  const copies=c.copies.filter(x=>x.destination_id===d.id);const kind=destinationKind(d),presentation=destinationPresentation(d);
  const measured=copies.filter(x=>Number.isFinite(x.stored_bytes)&&x.stored_bytes>=0);
  const unavailable=Boolean(d.native_error);
  return {...d,label:presentation.label,kind,color:presentation.color||COLORS[kind],copies,
   count:unavailable?null:copies.length,bytes:unavailable?null:copies.length&&!measured.length?null:measured.reduce((s,x)=>s+x.stored_bytes,0),
   lastKnownCount:copies.length,lastKnownBytes:copies.length&&!measured.length?null:measured.reduce((s,x)=>s+x.stored_bytes,0),
   unknownSizes:copies.length-measured.length,verified:copies.filter(x=>x.integrity==='passed').length,
   latest:copies.length?pointById.get(copies[0].point_id):null,unavailable};
 }).sort((a,b)=>({local:0,pbs:1,nas:2,cloud:3}[a.kind]-{local:0,pbs:1,nas:2,cloud:3}[b.kind])||a.label.localeCompare(b.label));
 const measured=c.copies.filter(x=>Number.isFinite(x.stored_bytes)&&x.stored_bytes>=0);
 return {catalog:c,pointById,destinations,flowDestinations:destinations.filter(d=>d.count>0||d.unavailable&&d.lastKnownCount>0).map(d=>d.unavailable?{...d,count:d.lastKnownCount,bytes:d.lastKnownBytes,stale:true}:{...d,stale:false}),
  copies:c.copies,totalBytes:measured.length?measured.reduce((s,x)=>s+x.stored_bytes,0):c.copies.length?null:0,
  unknownSizes:c.copies.length-measured.length,latest:c.points[0]||null,verified:c.copies.filter(x=>x.integrity==='passed').length};
}
export function filterCopies(model,{query='',destination='',days='all'}={},now=Date.now()){
 const term=query.trim().toLocaleLowerCase('pt-BR');const after=days==='all'?-Infinity:now-Number(days)*86400000;
 return model.copies.filter(c=>{
  const p=model.pointById.get(c.point_id),d=model.destinations.find(d=>d.id===c.destination_id);
  return (!destination||c.destination_id===destination)&&(!term||[p?.name,d?.label,c.provider_copy_id].some(x=>String(x||'').toLocaleLowerCase('pt-BR').includes(term)))&&Date.parse(p?.created_at)>=after;
 });
}
export function flowGeometry(destinations,width=900,height=340){
 const rows=destinations.filter(d=>Number.isInteger(d.count)&&d.count>0),total=rows.reduce((s,d)=>s+d.count,0);
 if(!total)return {total:0,source:null,rows:[]};
 const n=rows.length,h=Math.max(height,n*66+20),gap=8;
 // Preserve the count ratio while fitting the widest ribbon inside its card.
 let usable=Math.min(190,h*.55,38*total/Math.max(...rows.map(d=>d.count)));
 const required=()=>rows.reduce((sum,d)=>sum+Math.max(54,d.count/total*usable),0)+gap*(n-1);
 while(required()>h-24)usable*=.9;
 const sourceTop=(h-usable)/2;let targetTop=(h-required())/2;
 const x1=218,x2=width-236;let offset=0;
 return {total,height:h,source:{x:26,y:sourceTop,width:192,height:usable},rows:rows.map((d,i)=>{
  const thickness=d.count/total*usable,block=Math.max(54,thickness),center=targetTop+block/2;targetTop+=block+gap;
  const y1=sourceTop+offset,y2=center-thickness/2;offset+=thickness;
  const mid=(x1+x2)/2;
  return {...d,x:x2,y:center-25,width:216,height:50,thickness,
   ribbon:`M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2} L${x2},${y2+thickness} C${mid},${y2+thickness} ${mid},${y1+thickness} ${x1},${y1+thickness} Z`,
   centerline:`M${x1},${y1+thickness/2} C${mid},${y1+thickness/2} ${mid},${center} ${x2},${center}`};
 })};
}
export function reportRows(model,copies){
 return copies.map(c=>{const p=model.pointById.get(c.point_id),d=model.destinations.find(x=>x.id===c.destination_id);
  return {backup:p?.name||c.name,criado_em:p?.created_at||'',destino:d?.label||'',tamanho_bytes:c.stored_bytes??'',tamanho_gb:c.stored_bytes==null?'':(c.stored_bytes/1e9).toFixed(2),
   disponibilidade:c.availability,integridade:c.integrity,sha256:c.copy_verification?.destination_sha256||'',verificado_em:c.copy_verification?.validated_at||''};});
}
export function csvReport(rows){
 const keys=['backup','criado_em','destino','tamanho_bytes','tamanho_gb','disponibilidade','integridade','sha256','verificado_em'];
 const quote=v=>{let s=String(v??'');if(/^[\s]*[=+@-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"';};
 return '\ufeff'+[keys,...rows.map(r=>keys.map(k=>r[k]))].map(r=>r.map(quote).join(';')).join('\r\n');
}
