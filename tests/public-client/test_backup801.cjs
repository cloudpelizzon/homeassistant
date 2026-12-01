const fs=require('fs'),vm=require('vm'),assert=require('assert');
const classes=new Map();const ctx={CustomEvent:class{constructor(type,options){this.type=type;Object.assign(this,options)}},HTMLElement:class{},customElements:{get:n=>classes.get(n),define:(n,c)=>classes.set(n,c)},document:{},window:{addEventListener(){},removeEventListener(){},location:{assign:path=>{ctx.lastPath=path}}},console,confirm:()=>true,setTimeout:()=>0};
vm.runInNewContext(fs.readFileSync('custom_components/cloudpelizzon/ui/core/panel.js','utf8').replace(/^import .*;\r?$/gm,''),ctx);
const p=classes.get('cloudpelizzon-core-panel').prototype,c=Object.create(p);c.esc=x=>String(x);c.data={status_verified:true};
assert.equal(c.presentationItems629('CP-BACKUP').length,10);
const home=c.renderHomeCarousel('CP-BACKUP'),details=c.renderHomeCarousel('CP-BACKUP',true);
assert.equal((home.match(/data-home-slide=/g)||[]).length,11);assert(home.includes('catalog477/cp-backup.webp'));
assert.equal((details.match(/data-home-slide=/g)||[]).length,10);assert(!details.includes('catalog477/cp-backup.webp'));assert(!home.includes('11-plataforma'));
let opened;c.dispatchEvent=e=>{opened=e};c.openModule('/cloudpelizzon-backup');assert.equal(opened.detail.path,'/cloudpelizzon-backup');assert.equal(opened.bubbles,true);assert.equal(ctx.lastPath,undefined);
const m={sku:'CP-BACKUP',name:'Backup',license:{allowed:true,status:'licensed'},backup_verified:true,backup_status:'licensed',installed:false,local_installed:false};
c.moduleBySku=()=>m;c.cpAllowed=()=>true;c.cpModuleStatus=()=> 'Licenciado';c.cpTrialActive=()=>false;c.requestButton161=()=>'';c.v2Remaining=()=>'';c.v2TrialButton=()=>'';c.renderModuleStories=()=>'';
const html=c.renderDetail('CP-BACKUP');assert(html.includes('data-backup-install147="paid"'));assert(!html.includes('data-updates'));assert(!html.includes('A integração local deste módulo está em preparação'));
let consent=false,calls=[];const card={nodes:[],querySelector:()=>({textContent:'CP-BACKUP'}),append(node){this.nodes.push(node)}};
class Updater{render(){}querySelectorAll(){return[card]}async load(){}}
const context={customElements:{get:()=>Updater},document:{createElement:tag=>({tag,style:{},isConnected:true})},confirm:()=>consent,alert(){},location:{}};
const source=fs.readFileSync('custom_components/cloudpelizzon/ui/updater/panel.js','utf8').split('/* Licensed Backup installation is delivered')[1];vm.runInNewContext('/* Licensed Backup installation is delivered'+source,context);
(async()=>{
let trialConsent=false,trialCalls=[];ctx.confirm=()=>trialConsent;c.toast=()=>{};c.load=async()=>{};c._hass={callWS:async msg=>{trialCalls.push(msg);return{configuration_status:'create_entry'}}};
await c.installBackup147('trial');assert.equal(trialCalls.length,0);
trialConsent=true;await c.installBackup147('trial');assert.equal(trialCalls.length,1);assert.equal(trialCalls[0].mode,'trial');assert.equal(trialCalls[0].confirmed,true);assert.equal(trialCalls[0].type,'cloudpelizzon/backup/install');
const t={sku:'CP-BACKUP',backup_verified:true,backup_status:'trial_active',trial:{blocks_at:new Date(Date.now()+60000).toISOString()}};
assert.equal(c.moduleState229(t),'trial');t.trial.blocks_at=new Date(Date.now()-1).toISOString();assert.equal(c.moduleState229(t),'expired');t.backup_verified=false;assert.equal(c.moduleState229(t),'unknown');
const u=new Updater();u.data={components:[{sku:'CP-BACKUP',license_active:true}]};u.ws=async(type,args)=>{calls.push({type,args});return{configuration_status:'create_entry'}};u.load=async()=>{};u.render();const button=card.nodes.find(n=>n.tag==='button');assert(button);await button.onclick();assert.equal(calls.length,0);consent=true;await button.onclick();assert.equal(calls.length,1);assert.equal(calls[0].type,'cloudpelizzon/backup/install');assert.equal(calls[0].args.mode,'paid');assert.equal(calls[0].args.confirmed,true);
card.nodes=[];u.data={components:[{sku:'CP-BACKUP',license_active:false}]};u.render();assert(!card.nodes.some(n=>n.tag==='button'));assert(card.nodes.some(n=>n.innerHTML?.includes('/backup')));
console.log('Backup: platform navigation, explicit Trial activation, expiry, gallery, paid consent and docs passed; no network or restore.');})().catch(e=>{console.error(e);process.exitCode=1});
