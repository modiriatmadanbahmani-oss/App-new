from pathlib import Path
import hashlib
ROOT=Path('.')
APPS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
PATCHES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
def once(s,a,b,label,p):
 n=s.count(a)
 if n!=1: raise SystemExit(f'{label}: expected one anchor in {p}, found {n}')
 return s.replace(a,b,1)
for p in APPS:
 s=p.read_text(encoding='utf-8')
 s=once(s,"const plate=[record?.plateLeft,record?.plateLetter,record?.plateMiddle,record?.plateRight];",
 """const rawPlate=String(record?.['شماره پلاک']||'').trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/ایران|IRAN/gi,' ').split(/\\s+/).filter(Boolean);if(rawPlate[1]==='-')rawPlate[1]='';
    const plate=[record?.plateLeft||rawPlate[0]||'',record?.plateLetter||rawPlate[1]||'',record?.plateMiddle||rawPlate[2]||'',record?.plateRight||rawPlate[3]||''];
    const faPlate=s=>String(s||'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);""",'plate source',p)
 s=once(s,"const plateHtml=`<div class=\"lp-plate\" dir=\"ltr\"><img src=\"${escP(plateUrl)}\"><span class=\"lp-p1\">${escP(plate[0]||'')}</span><span class=\"lp-p2\">${escP(plate[1]||'')}</span><span class=\"lp-p3\">${escP(plate[2]||'')}</span><span class=\"lp-p4\">${escP(String(plate[3]||'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]))}</span></div>`;",
 "const plateHtml=`<div class=\"lp-plate\" dir=\"ltr\"><img src=\"${escP(plateUrl)}\"><span class=\"lp-p1\">${escP(faPlate(plate[0]))}</span><span class=\"lp-p2\">${escP(plate[1]||'')}</span><span class=\"lp-p3\">${escP(faPlate(plate[2]))}</span><span class=\"lp-p4\">${escP(faPlate(plate[3]))}</span></div>`;",'plate preview',p)
 s=once(s,"const details=[['نام معدن',val('معدن')],['نام و نام خانوادگی راننده',val('نام و نام خانوادگی راننده','نام راننده')],['شماره تلفن راننده',val('شماره تلفن راننده')],['مدل خودرو',val('مدل خودرو')],['نوع بار',val('نوع بار')],['مقصد بار',val('مقصد بارگیری')],['تاریخ',val('تاریخ')],['ساعت',val('ساعت')],['مختصات جغرافیایی',val('GPS محل بارگیری','عرض جغرافیایی GPS')]];",
 "const details=[['نام معدن',val('معدن')],['نام و نام خانوادگی راننده',val('نام و نام خانوادگی راننده','نام راننده')],['شماره تلفن راننده',val('شماره تلفن راننده')],['مدل خودرو',val('مدل خودرو')],['نوع بار',val('نوع بار')],['مقصد بار',val('مقصد بارگیری')],['تاریخ',val('تاریخ')],['ساعت',val('ساعت')],['مختصات GPS',[val('عرض جغرافیایی GPS'),val('طول جغرافیایی GPS')].filter(Boolean).join(' ، ')],['وزن بار ارسالی',val('وزن بار','وزن خالص')]];",'preview details',p)
 s=once(s,"#loadingA4Confirm .lp-p2{left:32%;width:17%;font-size:clamp(15px,3vw,30px)}","#loadingA4Confirm .lp-p2{left:32%;width:17%;font-size:clamp(15px,3vw,30px);background:#fff;z-index:2}",'plate letter overlay',p)
 s=once(s,"if(a)a.value=Number(lat).toFixed(7);if(b)b.value=Number(lon).toFixed(7);if(c)c.value=Number(lat).toFixed(7)+', '+Number(lon).toFixed(7);",
 "const dms=(v,isLat)=>{const n=Number(v);if(!Number.isFinite(n))return '';const dir=isLat?(n<0?'S':'N'):(n<0?'W':'E');const q=Math.abs(n),d=Math.floor(q),m=Math.floor((q-d)*60),sec=((q-d)*60-m)*60;return d+'° '+m+'′ '+sec.toFixed(2)+'″ '+dir};if(a)a.value=dms(lat,true);if(b)b.value=dms(lon,false);if(c)c.value=Number(lat).toFixed(7)+', '+Number(lon).toFixed(7);",'GPS DMS display',p)
 s=s.replace("r['GPS محل بارگیری']=[r['عرض جغرافیایی GPS'],r['طول جغرافیایی GPS']].filter(Boolean).join(', ');","r['GPS محل بارگیری']=String(r['GPS محل بارگیری']||'').trim();")
 s=s.replace("['مختصات محل بارگیری',[val(r,'عرض جغرافیایی GPS'),val(r,'طول جغرافیایی GPS')].filter(Boolean).join(' ، ')]];","['مختصات GPS',[val(r,'عرض جغرافیایی GPS'),val(r,'طول جغرافیایی GPS')].filter(Boolean).join(' ، ')],['وزن بار ارسالی',val(r,'وزن بار','وزن خالص')]];",1)
 s=s.replace(".replace(/ایران|IRAN/gi,' ').replace(/\\s+/g,' ').trim().split(' ');",".replace(/ایران|IRAN/gi,' ').replace(/-/g,' ').replace(/\\s+/g,' ').trim().split(' ').filter(Boolean);")
 p.write_text(s,encoding='utf-8')
CSS="""/* FIX466 loading form vertical layout */
#loadingForm{display:flex!important;flex-direction:column!important;align-items:stretch!important;width:100%!important;max-width:100%!important;grid-template-columns:none!important;gap:0!important;box-sizing:border-box!important}
#loadingForm>*:not(input[type=hidden]){display:block!important;grid-column:1/-1!important;width:100%!important;max-width:100%!important;box-sizing:border-box!important}
#loadingForm>label{margin:10px 0 5px!important;text-align:right!important}
#loadingForm input,#loadingForm select,#loadingForm textarea{max-width:100%!important;box-sizing:border-box!important}
#loadingForm .iranPlateBox{width:min(100%,430px)!important;margin:10px auto!important}
#loadingForm .loadingGpsStack{display:flex!important;flex-direction:column!important;width:100%!important;gap:6px!important}
#loadingForm .loadingGpsStack input{direction:ltr!important;text-align:center!important;font-size:15px!important}
#loadingA4Confirm .lp-details{grid-template-columns:1fr 1fr!important}
#loadingA4Confirm .lp-p2{background:#fff!important;z-index:2!important}
"""
JS="""/* FIX466 Persian digits in loading plate only */
(function(){const old=window.loadingPage;if(typeof old!=='function'||old.__fix466)return;const fa=s=>String(s??'').replace(/[0-9٠-٩]/g,d=>d>='0'&&d<='9'?'۰۱۲۳۴۵۶۷۸۹'[+d]:'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);const bind=()=>{const f=document.getElementById('loadingForm');if(!f||f.dataset.fix466)return;f.dataset.fix466='1';const norm=e=>{if(!e)return;const v=fa(e.value).replace(/[^۰-۹]/g,'').slice(0,Number(e.maxLength)||3);if(v!==e.value)e.value=v};['plateLeft','plateMiddle','plateRight'].forEach(n=>{const e=f.elements.namedItem(n);if(e){norm(e);e.addEventListener('input',()=>norm(e));e.addEventListener('change',()=>norm(e));}});f.addEventListener('submit',()=>['plateLeft','plateMiddle','plateRight'].forEach(n=>norm(f.elements.namedItem(n))),true)};const wrapped=function(){const r=old.apply(this,arguments);bind();setTimeout(bind,0);return r};wrapped.__fix466=true;window.loadingPage=wrapped})();"""
for p in PATCHES:
 s=p.read_text(encoding='utf-8')
 if 'FIX466 loading form vertical layout' not in s:
  s+='\n(function(){if(document.getElementById("fix466LoadingLayout"))return;const st=document.createElement("style");st.id="fix466LoadingLayout";st.textContent='+repr(CSS)+';document.head.appendChild(st)})();\n'
 if 'FIX466 Persian digits in loading plate only' not in s:s+='\n'+JS+'\n'
 p.write_text(s,encoding='utf-8')
for group,label in [(APPS,'app.js'),(PATCHES,'patches.js')]:
 hs=[hashlib.sha256(p.read_bytes()).hexdigest() for p in group]
 if len(set(hs))!=1:raise SystemExit(f'FIX466 {label} mirrors differ: {hs}')
print('FIX466 applied: Persian plate digits, letter overlay, DMS GPS, one-column loading form, and sent weight beside GPS.')
