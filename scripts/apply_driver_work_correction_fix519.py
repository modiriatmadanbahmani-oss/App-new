from pathlib import Path
import hashlib

R=Path("."); A=R/"app/src/main/assets/www"; P=A/"patches.js"; APP=A/"app.js"
if not P.is_file() or not APP.is_file(): raise SystemExit("FIX519 source missing")
p=P.read_text(encoding="utf-8"); a=APP.read_text(encoding="utf-8")
PATCH=r"""
/* FIX519: driver work calculation, persistent multi-level Android Back, detail actions and bottom rule. */
(function fix519(){
 if(window.__FIX519__)return;window.__FIX519__=true;
 const root=()=>document.getElementById('view'), clean=s=>String(s??'').replace(/\s+/g,' ').trim();
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const pick=(r,ks)=>{for(const k of ks)if(r?.[k]!=null&&String(r[k]).trim()!=='')return r[k];return ''};
 const num=v=>{let n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)&&n>0?n:0};
 const tm=v=>{let m=en(v).trim().match(/^(\d{1,2})\s*[:：٫.]\s*(\d{1,2})/);if(!m)return null;let h=+m[1],n=+m[2];return h<=47&&n<=59?h*60+n:null};
 const contract=v=>{let s=en(v).trim();if(/نیم\s*ساعت/.test(s))return 30;if(/یک\s*ربع/.test(s))return 15;if(/سه\s*ربع/.test(s))return 45;let m=s.match(/(\d+)\s*[:：]\s*(\d+)/);if(m)return +m[1]*60+(+m[2]);m=s.match(/(\d+(?:\.\d+)?)\s*ساعت/);let n=s.match(/(\d+(?:\.\d+)?)\s*دقیق/);if(m||n)return Math.round(+(m?.[1]||0)*60+(n?.[1]||0));return num(s)};
 function minutes(r){let s=tm(pick(r,['شروع','ساعت شروع','ساعت شروع کار','شروع کار'])),e=tm(pick(r,['پایان','ساعت پایان','ساعت پایان کار','اتمام کار']));if(s===null||e===null)return 0;let span=e-s;if(span<0)span+=1440;let d=(String(pick(r,['کسر صبحانه اعمال شود']))==='بله'?contract(pick(r,['صبحانه','کسر صبحانه (دقیقه)'])):0)+(String(pick(r,['کسر ناهار اعمال شود']))==='بله'?contract(pick(r,['ناهار','کسر ناهار (دقیقه)'])):0)+num(pick(r,['تعمیر','تعمیرات','توقف تعمیرات (دقیقه)']))+num(pick(r,['جریمه','کسر تخلف (دقیقه)']));return Math.max(0,span-d)}
 window.driverWorkMinutes=minutes;
 window.calcWorkTime=function(){let f=document.getElementById('workForm');if(!f)return 0;let r=Object.fromEntries(new FormData(f)),m=minutes(r),u=String(r['نوع توافق']||''),rate=num(r['مبلغ قرارداد']),pay=u.includes('ساعتی')?Math.round(m/60*rate):num(r['مبلغ کارکرد برآوردی']);let n=document.getElementById('workNet'),h=document.getElementById('workNetMinutes'),v=document.getElementById('workPayValue');if(n)n.value=fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه');if(h)h.value=m;if(v)v.value=fa(pay.toLocaleString('en-US'));let t=document.getElementById('workTotal'),p=document.getElementById('workPay');if(t)t.textContent='کارکرد خالص: '+fa(Math.floor(m/60)+' ساعت و '+m%60+' دقیقه');if(p)p.textContent='مبلغ برآوردی: '+pay.toLocaleString('fa-IR')+' تومان';return m};
 document.addEventListener('input',e=>{if(e.target?.closest?.('#workForm'))window.calcWorkTime()},true);
 document.addEventListener('change',e=>{if(e.target?.closest?.('#workForm'))window.calcWorkTime()},true);
 const heading=()=>clean(root()?.querySelector('.page h2')?.textContent||'');
 const detail=()=>/جزئیات کارکرد/.test(heading());
 const folder=()=>/^📁/.test(heading())||!!root()?.querySelector('.page.driverWorkFoldersPage');
 const history=()=>/فهرست و سوابق راننده‌ها/.test(heading())||!!root()?.querySelector('#fix384DriverFolders');
 const menu=()=>/کارکرد راننده‌ها/.test(heading())&&!!root()?.querySelector('.page .tile');
 let folderHTML=null,folderY=0,detailIndex=-1;
 function saveFolder(){let v=root();if(v&&!detail()){folderHTML=v.innerHTML;folderY=window.scrollY||0}}
 function restoreFolder(){let v=root();if(!v||!folderHTML)return false;v.innerHTML=folderHTML;window.scrollTo(0,folderY);folderHTML=null;detailIndex=-1;return true}
 const oldDetail=window.driverWorkDetail;
 if(typeof oldDetail==='function'&&!oldDetail.__fix519){const wrapped=function(i){saveFolder();detailIndex=Number(i);let x=oldDetail.apply(this,arguments);setTimeout(decorate,0);return x};wrapped.__fix519=true;window.driverWorkDetail=wrapped}
 function decorate(){let page=root()?.querySelector('.page');if(!page)return;if(detail()){page.classList.add('fix519DriverDetailPage');page.querySelectorAll('hr').forEach(x=>x.remove());page.style.setProperty('border','0','important');page.style.setProperty('box-shadow','none','important');page.querySelectorAll(':scope > *').forEach(x=>{x.style.setProperty('border-bottom','0','important');x.style.setProperty('box-shadow','none','important')});let del=[...page.querySelectorAll('button')].find(b=>/حذف این ثبت/.test(clean(b.textContent)));if(del&&!del.closest('.fix519DetailActions')){page.querySelectorAll('button').forEach(b=>{if(/ویرایش ثبت/.test(clean(b.textContent)))b.remove()});let row=document.createElement('div');row.className='fix519DetailActions';row.style.cssText='display:flex;gap:10px;width:100%;margin:12px 0;flex-wrap:nowrap';let edit=document.createElement('button');edit.type='button';edit.textContent='ویرایش ثبت';edit.style.cssText='flex:1;min-width:0;margin:0';edit.onclick=()=>window.driverWorkEdit?.(detailIndex);del.style.cssText+=';flex:1;min-width:0;margin:0';del.parentNode.insertBefore(row,del);row.append(edit,del)}}}
 const oldBack=window.mineHandleSystemBack;
 function systemBack(){if(detail()&&folderHTML){restoreFolder();return true}if(folder()){window.driverWorkRecordsPage?.();return true}if(history()){window.driverWorkMenuPage?.();return true}if(menu()){window.renderHome?.();return true}return typeof oldBack==='function'?oldBack.apply(this,arguments)!==false:true}
 window.mineHandleSystemBack=systemBack;window.mineRouteStackBack=systemBack;window.mineBackController=window.mineBackController||{};window.mineBackController.back=systemBack;
 document.addEventListener('click',e=>{let b=e.target?.closest?.('#view .page button.back');if(b&&detail()&&folderHTML){e.preventDefault();e.stopImmediatePropagation();restoreFolder()}},true);
 const css='#view .fix519DriverDetailPage,#view .fix519DriverDetailPage::before,#view .fix519DriverDetailPage::after,#view .fix519DriverDetailPage>*:last-child,#view .fix519DriverDetailPage>*:last-child::before,#view .fix519DriverDetailPage>*:last-child::after{border:0!important;border-bottom:0!important;box-shadow:none!important;outline:0!important;background-image:none!important}#view .fix519DriverDetailPage::before,#view .fix519DriverDetailPage::after,#view .fix519DriverDetailPage hr{content:none!important;display:none!important}#view .fix519DetailActions button{width:auto!important}';
 const style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
 const v=root();if(v)new MutationObserver(()=>setTimeout(decorate,0)).observe(v,{childList:true,subtree:true});
})();
"""
if "FIX519: driver work calculation" not in p:p += "\n"+PATCH+"\n"
P.write_text(p,encoding="utf-8")
for dest in (R/"patches.js",R/"WEB_VERSION/patches.js"):dest.write_bytes(P.read_bytes())
for n in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 files=[R/n,R/"WEB_VERSION"/n,A/n]
 if any(not x.is_file() for x in files) or len({hashlib.sha256(x.read_bytes()).hexdigest() for x in files})!=1:raise SystemExit("FIX519 runtime mirror mismatch: "+n)
for token in ("FIX519: driver work calculation","window.driverWorkMinutes=minutes","window.mineHandleSystemBack=systemBack","fix519DetailActions","fix519DriverDetailPage"):
 if token not in p:raise SystemExit("FIX519 audit failed: "+token)
if "function driverWorkDetail(" not in a:raise SystemExit("FIX519 original detail renderer missing")
print("FIX519 OK: robust time calculation; edit/delete aligned; detail bottom line removed; repeatable Back through detail/folder/history/menu; mirrors identical.")
