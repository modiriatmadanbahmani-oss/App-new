from pathlib import Path
p=Path("app/src/main/assets/www/app.js")
s=p.read_text(encoding="utf-8")
pairs=[
("const driver=[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ');","const driver=String(r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')).trim();"),
(r'''${input('نام راننده','نام راننده','required')}${input('نام خانوادگی راننده','نام خانوادگی راننده','required')}'''.strip(), r'''${input('نام و نام خانوادگی راننده','نام و نام خانوادگی راننده','required autocomplete="name"')}'''),
(r'''input('مبلغ توافقی هر ساعت','مبلغ توافقی هر ساعت (تومان)','class="moneyInput" inputmode="numeric" placeholder="تومان"')''', r'''`<div class="fix403-field"><label>مبلغ توافقی هر ساعت</label><input name="مبلغ توافقی هر ساعت (تومان)" class="moneyInput" inputmode="numeric" placeholder="مثلاً ۲٬۵۰۰٬۰۰۰" dir="rtl"><small class="fix403-money-hint">مبلغ را به تومان وارد کنید؛ اعداد فارسی و جداکننده سه‌رقمی خودکار اعمال می‌شود.</small></div>`'''),
("form.elements.namedItem('نام راننده').value=p.first||'';form.elements.namedItem('نام خانوادگی راننده').value=p.last||'';","form.elements.namedItem('نام و نام خانوادگی راننده').value=p.name||[p.first,p.last].filter(Boolean).join(' ');"),
("if(editing){for(const [k,v] of Object.entries(editing)){const el=form.elements.namedItem(k);if(el&&el.type==='checkbox')el.checked=v===true||v==='بله'||v==='فعال';else if(el&&el.type!=='file'&&el.type!=='hidden')el.value=v??'';}if(editing['معدن'])form.elements.namedItem('معدن').value=editing['معدن'];}","if(editing){for(const [k,v] of Object.entries(editing)){const el=form.elements.namedItem(k);if(el&&el.type==='checkbox')el.checked=v===true||v==='بله'||v==='فعال';else if(el&&el.type!=='file'&&el.type!=='hidden')el.value=v??'';}const full=editing['نام و نام خانوادگی راننده']||[editing['نام راننده'],editing['نام خانوادگی راننده']].filter(Boolean).join(' ');if(full)form.elements.namedItem('نام و نام خانوادگی راننده').value=full;if(editing['معدن'])form.elements.namedItem('معدن').value=editing['معدن'];}"),
("let r=Object.fromEntries(new FormData(form));\n        r['قرارداد فعال']","let r=Object.fromEntries(new FormData(form));\n        const fullDriver=String(r['نام و نام خانوادگی راننده']||'').trim().replace(/\\s+/g,' ');const nameParts=fullDriver.split(' ');r['نام و نام خانوادگی راننده']=fullDriver;r['نام راننده']=nameParts.shift()||'';r['نام خانوادگی راننده']=nameParts.join(' ');\n        r['قرارداد فعال']"),
("const full=[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ').trim()||'راننده بدون نام';","const full=String(r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')).trim()||'راننده بدون نام';"),
("const name=[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ').trim().replace(/\\s+/g,' ');","const name=String(r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')).trim().replace(/\\s+/g,' ');"),
("([r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')||'راننده')","(r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')||'راننده')"),
('<div class="subject">اجاره بیل مکانیکی همراه با اپراتور</div>','<div class="subject">قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور</div>'),
("g.fillText('اجاره بیل مکانیکی همراه با اپراتور',W-pad,pad+42);","g.fillText('قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);"),
(r'''<button type="button" onclick="window.fix403OpenSavedFile('${encodeURIComponent(g.key)}','${escv(f.id)}','print')">چاپ نسخه ذخیره‌شده</button> <button type="button" onclick="window.fix403DeleteSavedFile''', r'''<button type="button" onclick="window.fix403OpenSavedFile('${encodeURIComponent(g.key)}','${escv(f.id)}','print')">چاپ نسخه ذخیره‌شده</button> <button type="button" onclick="window.fix403OpenSavedFile('${encodeURIComponent(g.key)}','${escv(f.id)}','image')">ذخیره عکس صفحات</button> <button type="button" onclick="window.fix403DeleteSavedFile'''),
('<details class="fix403-driver-folder" ${n===0?\'open\':\'\'}>','<details class="fix403-driver-folder" data-driver-key="${escv(g.key)}" ${n===0||g.key===window.__fix403OpenDriverKey?\'open\':\'\'}>'),
("w.document.open();w.document.write(f.html);w.document.close();if(action==='print')setTimeout(()=>w.print(),700)};","w.document.open();w.document.write(f.html);w.document.close();if(action==='print')setTimeout(()=>w.print(),700);else if(action==='image')setTimeout(()=>w.saveAsImages&&w.saveAsImages(),900)};"),
(r'''<p class="notice">قرارداد ذخیره شده است. برای چاپ یا ذخیره PDF از دکمه زیر استفاده کنید.</p><button type="button" class="save" id="fix424Print">چاپ / ذخیره PDF</button>''', r'''<p class="notice">قرارداد ذخیره شد. پیش‌نمایش را بررسی کن؛ سپس تأیید کن تا پوشه اختصاصی راننده باز شود. از داخل پیش‌نمایش نیز امکان چاپ و ذخیره عکس صفحات وجود دارد.</p><button type="button" class="save" id="fix424ConfirmFolder">تأیید و بازکردن پوشه راننده</button><button type="button" class="save" id="fix424Print">چاپ / ذخیره PDF</button>'''),
("document.getElementById('fix424PreviewBack').onclick=()=>window.machineDossierCartable398(TYPE);\n            document.getElementById('fix424Print').onclick=()=>","document.getElementById('fix424PreviewBack').onclick=()=>window.machineDossierCartable398(TYPE);\n            document.getElementById('fix424ConfirmFolder').onclick=()=>{window.__fix403OpenDriverKey=leaseDriverKey(r,savedIndex);render(TYPE,-1);setTimeout(()=>{const folder=[...view.querySelectorAll('.fix403-driver-folder')].find(x=>x.dataset.driverKey===window.__fix403OpenDriverKey);if(folder){folder.open=true;folder.scrollIntoView({behavior:'smooth',block:'start'});}window.__fix403OpenDriverKey='';},80);};\n            document.getElementById('fix424Print').onclick=()=>"),
("if(contractHtml){\n            view.innerHTML=","if(contractHtml){\n            const folderKey=leaseDriverKey(r,savedIndex),folderFiles=leaseFolderFiles(folderKey);folderFiles.unshift({id:String(Date.now()),title:'قرارداد '+String(r['شماره قرارداد']||''),savedAt:new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'}),html:contractHtml});try{localStorage.setItem('leaseContractFiles:'+folderKey,JSON.stringify(folderFiles));}catch(folderSaveError){console.warn('Contract folder archive failed',folderSaveError);}\n            view.innerHTML=")
]
for i,(old,new) in enumerate(pairs,1):
    n=s.count(old)
    if n!=1: raise SystemExit(f"Patch {i}: expected one occurrence, got {n}")
    s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
css=Path("app/src/main/assets/www/style.css")
c=css.read_text(encoding="utf-8")
if ".fix403-money-hint" not in c:
    css.write_text(c+"\n/* FIX427: visible currency hint for hourly rental contract amount. */\n.fix403-money-hint{display:block;margin-top:5px;color:#58665f;font-size:.82rem;line-height:1.6}\n",encoding="utf-8")

# FIX427 cache bust: force Android WebView/service worker to load the patched assets.
index=Path("app/src/main/assets/www/index.html")
html=index.read_text(encoding="utf-8")
html=html.replace('style.css?v=426','style.css?v=427').replace('persist.js?v=426','persist.js?v=427')
index.write_text(html,encoding="utf-8")
persist=Path("app/src/main/assets/www/persist.js")
ps=persist.read_text(encoding="utf-8").replace('app.js?v=426','app.js?v=427').replace('patches.js?v=426','patches.js?v=427')
persist.write_text(ps,encoding="utf-8")
sw=Path("app/src/main/assets/www/sw.js")
ws=sw.read_text(encoding="utf-8").replace('mineapp-v38-fix426-cache-owner-option','mineapp-v39-fix427-contract-assets')
if 'mineapp-v39-fix427-contract-assets' not in ws:
    raise SystemExit("Service worker cache version was not updated")
sw.write_text(ws,encoding="utf-8")
print("FIX427 service-worker cache and asset URLs updated")

print("FIX427 contract patch applied")
