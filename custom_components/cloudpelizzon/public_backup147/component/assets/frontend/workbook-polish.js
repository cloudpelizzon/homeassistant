const X='http://schemas.openxmlformats.org/spreadsheetml/2006/main',R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';
const parse=s=>new DOMParser().parseFromString(s,'application/xml'),xml=d=>new XMLSerializer().serializeToString(d);
function node(doc,name,attrs={}){const n=doc.createElementNS(X,name);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n;}
export async function polishWorkbook(zip){
 const styles=parse(await zip.file('xl/styles.xml').async('string')),formats=styles.getElementsByTagNameNS(X,'cellXfs')[0],wrapped=new Map();
 function wrapStyle(index,center=false){const key=index+':'+center;if(wrapped.has(key))return wrapped.get(key);const original=formats.children[Number(index)]||formats.children[0],copy=original.cloneNode(true);let align=copy.getElementsByTagNameNS(X,'alignment')[0];if(!align){align=node(styles,'alignment');copy.append(align);}align.setAttribute('wrapText','1');align.setAttribute('vertical','center');if(center)align.setAttribute('horizontal','center');copy.setAttribute('applyAlignment','1');const id=String(formats.children.length);formats.append(copy);formats.setAttribute('count',formats.children.length);wrapped.set(key,id);return id;}
 const book=parse(await zip.file('xl/workbook.xml').async('string')),relations=parse(await zip.file('xl/_rels/workbook.xml.rels').async('string'));
 let names=book.getElementsByTagNameNS(X,'definedNames')[0];if(!names){names=node(book,'definedNames');book.documentElement.insertBefore(names,book.getElementsByTagNameNS(X,'calcPr')[0]||null);}
 for(const n of [...names.children])if(['_xlnm.Print_Area','_xlnm.Print_Titles'].includes(n.getAttribute('name')))n.remove();
 const sheets=[...book.getElementsByTagNameNS(X,'sheet')];
 for(let i=0;i<sheets.length;i++){
  const sheet=sheets[i],name=sheet.getAttribute('name'),id=sheet.getAttributeNS(R,'id'),rel=[...relations.documentElement.children].find(r=>r.getAttribute('Id')===id);if(!rel)continue;
  const target=rel.getAttribute('Target'),path=target.startsWith('/')?target.slice(1):'xl/'+target;const file=zip.file(path);if(!file)continue;
  const doc=parse(await file.async('string')),root=doc.documentElement,view=doc.getElementsByTagNameNS(X,'sheetView')[0];if(view){view.setAttribute('zoomScale','90');view.setAttribute('zoomScaleNormal','90');view.setAttribute('showGridLines','0');view.setAttribute('topLeftCell','A1');}
  const rows=[...doc.getElementsByTagNameNS(X,'row')],last=Math.max(8,...rows.map(r=>Number(r.getAttribute('r'))));
  for(const row of rows)if(Number(row.getAttribute('r'))>=8){for(const cell of row.children){const column=cell.getAttribute('r').replace(/\d/g,'');if(name!=='Resumo'||cell.getAttribute('t')==='inlineStr')cell.setAttribute('s',wrapStyle(cell.getAttribute('s')||'0',name==='Matriz'&&!['A','B'].includes(column)||name!=='Resumo'&&cell.getAttribute('t')!=='inlineStr'));}}
  const summary=name==='Resumo',lastCol=summary?'P':name==='Evolucao'?'F':'H';
  if(summary){
   const merges=doc.getElementsByTagNameNS(X,'mergeCells')[0];
   for(const merge of [...merges.children])if(/^[BGL][67]:/.test(merge.getAttribute('ref')))merge.remove();
   for(const [from,to] of [['G6','E6'],['G7','E7'],['L6','K6'],['L7','K7']]){const source=[...doc.getElementsByTagNameNS(X,'c')].find(c=>c.getAttribute('r')===from),target=[...doc.getElementsByTagNameNS(X,'c')].find(c=>c.getAttribute('r')===to);if(source){const copy=source.cloneNode(true);copy.setAttribute('r',to);if(target)target.parentNode.replaceChild(copy,target);else source.parentNode.append(copy);source.replaceChildren();source.removeAttribute('t');}}
   for(const ref of ['B6:D6','B7:D8','E6:J6','E7:J8','K6:P6','K7:P8'])merges.append(node(doc,'mergeCell',{ref}));merges.setAttribute('count',merges.children.length);
   for(const row of rows)row.replaceChildren(...[...row.children].sort((a,b)=>{const x=a.getAttribute('r').replace(/\d/g,''),y=b.getAttribute('r').replace(/\d/g,'');return x.length-y.length||x.localeCompare(y);}));
  }

  let margins=doc.getElementsByTagNameNS(X,'pageMargins')[0];if(!margins){margins=node(doc,'pageMargins');const drawing=doc.getElementsByTagNameNS(X,'drawing')[0];root.insertBefore(margins,drawing||null);}for(const [k,v] of Object.entries({left:.25,right:.25,top:.35,bottom:.35,header:.15,footer:.15}))margins.setAttribute(k,String(v));
  let setup=doc.getElementsByTagNameNS(X,'pageSetup')[0];if(!setup){setup=node(doc,'pageSetup');root.insertBefore(setup,margins.nextSibling);}for(const [k,v] of Object.entries({paperSize:9,orientation:'landscape',fitToWidth:1,fitToHeight:summary?1:0}))setup.setAttribute(k,String(v));
  let properties=doc.getElementsByTagNameNS(X,'sheetPr')[0];if(!properties){properties=node(doc,'sheetPr');root.insertBefore(properties,root.firstChild);}let pagePr=properties.getElementsByTagNameNS(X,'pageSetUpPr')[0];if(!pagePr){pagePr=node(doc,'pageSetUpPr');properties.append(pagePr);}pagePr.setAttribute('fitToPage','1');
  const area=node(book,'definedName',{name:'_xlnm.Print_Area',localSheetId:i});area.textContent=`'${name.replaceAll("'","''")}'!$A$1:$${lastCol}$${summary?35:last}`;names.append(area);
  if(!summary){const titles=node(book,'definedName',{name:'_xlnm.Print_Titles',localSheetId:i});titles.textContent=`'${name}'!$1:$7`;names.append(titles);const header=rows.find(r=>r.getAttribute('r')==='7');if(header){header.setAttribute('ht','38');header.setAttribute('customHeight','1');}}
  if(['Copias','Cobertura','Evolucao'].includes(name)){
   let filter=doc.getElementsByTagNameNS(X,'autoFilter')[0];if(!filter){filter=node(doc,'autoFilter');const data=doc.getElementsByTagNameNS(X,'sheetData')[0];root.insertBefore(filter,data.nextSibling);}filter.setAttribute('ref',`A7:${lastCol}${last}`);
  }
  zip.file(path,xml(doc));
 }
 zip.file('xl/workbook.xml',xml(book));zip.file('xl/styles.xml',xml(styles));return zip;
}
