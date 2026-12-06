'use strict';
/* Real publisher metadata, bounded DOM rendering, no installer mirroring. */
(()=>{
 const $=id=>document.getElementById(id),wrap=$('software-catalog');if(!wrap)return;
 const search=$('software-search'),platform=$('software-platform'),filters=$('software-filter'),counter=$('software-count');
 const text=value=>String(value||''),fold=value=>text(value).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const make=(tag,cls,value)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(value!==undefined)el.textContent=value;return el;};
 function official(value){try{const u=new URL(value);if(u.protocol!=='https:'||u.username||u.password||u.port||!u.hostname.includes('.')||/(?:^|\.)(?:localhost|local|internal|invalid)$/.test(u.hostname)||/^[\d.]+$|:/.test(u.hostname))return null;u.hash='';return u.href;}catch{return null;}}
 const ids=new Set(),urls=new Set(),all=[];
 for(const item of window.BL_TECH_SOFTWARE_CATALOG||[]){
  if(!item||typeof item!=='object'||!item.id||!item.name||!item.license||!item.category||!item.platform||!item.description)continue;
  const url=official(item.url);if(!url||ids.has(item.id)||urls.has(url))continue;
  ids.add(item.id);urls.add(url);all.push({...item,url,searchText:fold([item.name,item.description,item.category,item.platform].join(' '))});
 }
 const pageSize=36,params=new URL(location.href).searchParams,categories=['Sve',...new Set(all.map(x=>x.category))];
 let category=categories.includes(params.get('oblast'))?params.get('oblast'):'Sve',page=0;
 search.value=(params.get('pojam')||'').slice(0,240);
 if(platform&&[...platform.options].some(x=>x.value===params.get('platforma')))platform.value=params.get('platforma');
 for(const value of categories){const chip=make('button','store-chip',value);chip.type='button';chip.dataset.category=value;chip.setAttribute('aria-pressed',String(category===value));chip.onclick=()=>{category=value;page=0;draw(true);};filters.append(chip);}
 const nav=make('nav','store-catalog-bar');nav.setAttribute('aria-label','Stranice kataloga programa');
 const previous=make('button','button sm ghost','Prethodna'),next=make('button','button sm ghost','Sljedeća'),position=make('span','store-count');
 previous.type=next.type='button';position.setAttribute('role','status');position.setAttribute('aria-live','polite');position.setAttribute('aria-atomic','true');nav.append(previous,position,next);wrap.after(nav);
 previous.onclick=()=>{page--;draw(true);(previous.disabled?next:previous).focus();};next.onclick=()=>{page++;draw(true);(next.disabled?previous:next).focus();};
 function draw(updateURL=false){
  const query=fold(search.value).trim(),system=platform?.value||'Sve';
  const result=all.filter(x=>(category==='Sve'||category===x.category)&&(system==='Sve'||fold(x.platform).includes(fold(system)))&&x.searchText.includes(query));
  const pages=Math.max(1,Math.ceil(result.length/pageSize));page=Math.max(0,Math.min(page,pages-1));
  const fragment=document.createDocumentFragment();
  for(const item of result.slice(page*pageSize,(page+1)*pageSize)){
   const article=make('article','official-product'),header=make('div','official-product-head'),mark=make('div','official-product-mark',item.mark||'APP'),meta=make('div','official-product-meta');
   mark.setAttribute('aria-hidden','true');meta.append(make('span','eyebrow',item.category),make('h3','',item.name));header.append(mark,meta);
   const link=make('a','official-product-link','SLUŽBENA STRANICA ↗');link.href=item.url;link.target='_blank';link.rel='noopener noreferrer nofollow';link.setAttribute('aria-label','Otvori službenu stranicu za '+item.name+' (vanjska stranica)');
   article.append(header,make('p','',item.description),make('p','official-product-license',item.platform+' · Licenca prema katalogu: '+item.license),link);fragment.append(article);
  }
  if(!result.length)fragment.append(make('p','store-catalog-empty','Nema programa za odabrani pojam. Promijeni pretragu ili platformu.'));
  wrap.replaceChildren(fragment);counter.textContent=result.length+' OD '+all.length+' PROGRAMA · VANJSKE STRANICE IZDAVAČA';
  position.textContent='Stranica '+(page+1)+' od '+pages;previous.disabled=page===0;next.disabled=page===pages-1;nav.hidden=result.length<=pageSize;
  for(const el of filters.children)el.setAttribute('aria-pressed',String(el.dataset.category===category));
  if(updateURL){const url=new URL(location.href);for(const [key,value]of [['pojam',search.value.trim()],['oblast',category==='Sve'?'':category],['platforma',system==='Sve'?'':system]]){if(value)url.searchParams.set(key,value);else url.searchParams.delete(key);}history.replaceState(null,'',url);}
 }
 let pending;search.addEventListener('input',()=>{clearTimeout(pending);pending=setTimeout(()=>{page=0;draw(true);},100);});platform?.addEventListener('change',()=>{page=0;draw(true);});draw();
})();
