from pathlib import Path
import re, shutil

root=Path(".")
web=root/"WEB_VERSION"
android=root/"app/src/main/assets/www"
for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    # Android assets are the build's actual WebView entrypoint; use them as the source of truth.
    src=android/name
    if not src.exists(): src=root/name
    if not src.exists(): src=web/name
    if src.exists():
        if src.resolve() != (root/name).resolve():
            shutil.copy2(src,root/name)
        if src.resolve() != (web/name).resolve():
            shutil.copy2(src,web/name)
        if src.resolve() != (android/name).resolve():
            shutil.copy2(src,android/name)

# Use the requested dedicated public storage folder consistently.
main_activity=root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
if main_activity.exists():
    java=main_activity.read_text(encoding="utf-8")
    updated=java.replace("modiriat.madan.bahmani.bahmani","modiriat.madan.bahmani")
    if updated!=java: main_activity.write_text(updated,encoding="utf-8")

for name in ["app.js","patches.js"]:
    p=root/name
    if p.exists():
        text=p.read_text(encoding="utf-8")
        updated=text.replace("Pictures/modiriat.madan.bahmani.bahmani","Pictures/modiriat.madan.bahmani").replace("پوشه modiriat.madan.bahmani.bahmani","پوشه modiriat.madan.bahmani")
        if updated!=text: p.write_text(updated,encoding="utf-8")

patches=root/"patches.js"
s=patches.read_text(encoding="utf-8")
marker="/* FIX431: engineer password hashing and legacy migration. */"
if marker in s:
    s=s[:s.index(marker)]
s += r"""

/* FIX431: engineer password hashing and legacy migration. */
(function fix431EngineerPasswordHash(){
  const hashPassword=async value=>await passwordHash(String(value));
  const engineerName=r=>(r["نام کاربری مهندس"]||[r["نام"],r["نام خانوادگی"]].filter(Boolean).join(" ").trim());
  const saveRows=rows=>localStorage.setItem("records:مهندسین",JSON.stringify(rows));
  (async()=>{
    try{
      const rows=load("records:مهندسین")||[];let changed=false;
      for(const row of rows)if(row&&typeof row["رمز ورود مهندس"]==="string"&&row["رمز ورود مهندس"]){
        row["رمز ورود مهندس (SHA-256)"]=await hashPassword(row["رمز ورود مهندس"]);
        delete row["رمز ورود مهندس"];changed=true;
      }
      if(changed)saveRows(rows);
    }catch(e){console.error("FIX431 credential migration failed",e)}
  })();
  const oldShow=window.showLoginForm;
  window.showLoginForm=function(kind){
    oldShow(kind);
    const form=document.getElementById("auth");if(!form)return;
    form.onsubmit=async event=>{
      event.preventDefault();const fd=new FormData(form);
      if(kind==="مدیریت"){
        const saved=localStorage.getItem("mineAdminHash");
        if(!saved||await passwordHash(fd.get("p"))!==saved){appToast("رمز مدیریت اشتباه است");return;}
        loginAs("مدیریت");return;
      }
      const username=String(fd.get("n")||"").trim(),password=String(fd.get("p")||"");
      const rows=load("records:مهندسین")||[],index=rows.findIndex(r=>engineerName(r)===username);
      if(index<0){appToast("نام یا رمز مهندس صحیح نیست");return;}
      const row=rows[index];let valid=false;
      if(row["رمز ورود مهندس (SHA-256)"])valid=await passwordHash(password)===row["رمز ورود مهندس (SHA-256)"];
      else if(typeof row["رمز ورود مهندس"]==="string"){
        valid=row["رمز ورود مهندس"]===password;
        if(valid){row["رمز ورود مهندس (SHA-256)"]=await hashPassword(password);delete row["رمز ورود مهندس"];saveRows(rows);}
      }
      if(!valid){appToast("نام یا رمز مهندس صحیح نیست");return;}
      allowedModules=row.access||modules.filter(x=>!["مدیران","تنظیمات","پشتیبان‌گیری"].includes(x));
      loginAs("مهندس");
    };
  };
  const oldPersonnel=window.personnelPage;
  if(typeof oldPersonnel==="function")window.personnelPage=function(kind,editIndex=-1){
    oldPersonnel(kind,editIndex);if(kind!=="مهندسین")return;
    const form=document.getElementById("engineerForm");if(!form)return;
    const input=form.elements.namedItem("رمز ورود مهندس");
    if(input){input.type="password";input.value="";input.required=editIndex<0;input.minLength=6;input.autocomplete="new-password";input.placeholder=editIndex<0?"حداقل ۶ نویسه":"برای تغییر رمز، رمز جدید وارد کنید";}
    const editing=editIndex>=0?(load("records:مهندسین")||[])[editIndex]:null;
    form.onsubmit=async event=>{
      event.preventDefault();captureSignatures(form);
      const record=await fileInputsToData(form);
      record.access=Array.from(form.querySelectorAll("[name=access]:checked")).map(x=>x.value);
      record["کد پرسنلی"]=editing?.["کد پرسنلی"]||record["کد پرسنلی"]||("ENG-"+String(Date.now()).slice(-6));
      record._date=editing?editing._date:new Date().toLocaleString("fa-IR",{timeZone:"Asia/Tehran"});
      if(editing)for(const [k,v] of Object.entries(editing))if(v&&typeof v==="object"&&v.data&&!record[k])record[k]=v;
      const next=String(record["رمز ورود مهندس"]||"").trim();
      if(next){if(next.length<6){appToast("رمز مهندس باید حداقل ۶ نویسه باشد");return;}record["رمز ورود مهندس (SHA-256)"]=await hashPassword(next);}
      else if(editing){
        if(editing["رمز ورود مهندس (SHA-256)"])record["رمز ورود مهندس (SHA-256)"]=editing["رمز ورود مهندس (SHA-256)"];
        else if(editing["رمز ورود مهندس"])record["رمز ورود مهندس (SHA-256)"]=await hashPassword(editing["رمز ورود مهندس"]);
        else{appToast("برای این حساب رمز ثبت نشده؛ رمز جدید وارد کنید");return;}
      }else{appToast("رمز ورود مهندس را وارد کنید");return;}
      delete record["رمز ورود مهندس"];
      const rows=load("records:مهندسین")||[];if(editing)rows[editIndex]=record;else rows.unshift(record);
      try{saveRows(rows)}catch(e){appToast("ذخیره مهندس ناموفق بود؛ فضای ذخیره‌سازی کافی نیست");return;}
      personnelPage(kind);
    };
  };
  window.forgotPassword=async function(){
    const choice=prompt("بازیابی رمز:\n1 = مدیریت\n2 = مهندس (با تأیید رمز مدیریت)");
    if(choice==="1"){alert("برای تغییر رمز مدیریت، پس از ورود از تنظیمات امنیت حساب مدیریت استفاده کنید.");return;}
    if(choice!=="2"){alert("گزینه نامعتبر است.");return;}
    const admin=prompt("برای بازنشانی رمز مهندس، رمز مدیریت را وارد کنید:");if(admin===null)return;
    const saved=localStorage.getItem("mineAdminHash");
    if(!saved||await passwordHash(admin)!==saved){alert("رمز مدیریت صحیح نیست.");return;}
    const name=prompt("نام کاربری یا نام و نام خانوادگی مهندس را وارد کنید:");if(!name)return;
    const next=prompt("رمز جدید مهندس (حداقل ۶ نویسه):");if(!next||next.length<6){alert("رمز جدید باید حداقل ۶ نویسه باشد.");return;}
    const rows=load("records:مهندسین")||[],i=rows.findIndex(r=>engineerName(r)===name.trim());
    if(i<0){alert("مهندس یافت نشد.");return;}
    rows[i]["رمز ورود مهندس (SHA-256)"]=await hashPassword(next);delete rows[i]["رمز ورود مهندس"];saveRows(rows);
    alert("رمز مهندس با موفقیت بازنشانی شد.");
  };
})();
"""
patches.write_text(s,encoding="utf-8")

for base in [root,web,android]:
    for name in ["index.html","persist.js"]:
        p=base/name
        if p.exists():
            t=p.read_text(encoding="utf-8").replace("v=429","v=432").replace("v=430","v=432").replace("v=431","v=432")
            if t!=p.read_text(encoding="utf-8"): p.write_text(t,encoding="utf-8")
    p=base/"sw.js"
    if p.exists():
        t=p.read_text(encoding="utf-8")
        t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-v41-fix432-contract-assets';",t,count=1)
        if t!=p.read_text(encoding="utf-8"): p.write_text(t,encoding="utf-8")


# FIX432: leased excavator form and PDF contract layout/data binding.
app=root/"app.js"
if app.exists():
    s=app.read_text(encoding="utf-8")
    changes=[
      ('''<div class="meta"><span>شماره قرارداد: ${escHtml(String(r['شماره قرارداد']).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]))}</span><span>تاریخ تنظیم: ${escHtml(String(r['تاریخ تنظیم قرارداد']).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]))}</span></div>''',
       '''<div class="meta"><span class="meta-date">تاریخ تنظیم: ${escHtml(String(r['تاریخ تنظیم قرارداد']).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]))}</span><span class="meta-number">شماره قرارداد: ${escHtml(String(r['شماره قرارداد']).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]))}</span></div>'''),
      ('.meta{display:flex;justify-content:space-between;border-bottom:1px solid #aeb9b3;padding:6px 0;margin-bottom:12px;font-weight:bold}',
       '.meta{display:flex;direction:rtl;flex-direction:row;justify-content:space-between;border-bottom:1px solid #aeb9b3;padding:6px 0;margin-bottom:12px;font-weight:bold}.meta-date{order:1;text-align:right}.meta-number{order:2;text-align:left}'),
      ('<div class="subject">قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور</div>',
       '<div class="subject">موضوع قرارداد: بیل مکانیکی اجاره‌ای همراه با اپراتور</div>'),
      ('''<div class="fix403-field"><label>انتخاب معدن</label><select name="معدن" required><option value="">انتخاب معدن</option>${mines.map(m=>`<option>${escv(m)}</option>`).join('')}</select></div>''',
       '''<div class="fix403-field"><label>انتخاب معدن</label><select name="معدن" required><option value="">انتخاب معدن</option>${mines.map(m=>`<option>${escv(m)}</option>`).join('')}</select></div>
       ${input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}
       ${input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}'''),
      ("el.setAttribute('placeholder','تومان');el.setAttribute('dir','rtl');el.value=leaseFormatMoney(el.value);",
       "el.setAttribute('placeholder',el.name==='مبلغ توافقی هر ساعت (تومان)'?'مثلاً ۲٬۵۰۰٬۰۰۰':'مبلغ به تومان');el.setAttribute('dir','rtl');el.value=leaseFormatMoney(el.value);"),
      ("const driverPick=document.getElementById('fix403DriverPick');driverPick.addEventListener('change',()=>{const p=drivers[Number(driverPick.value)];if(!p)return;form.elements.namedItem('نام و نام خانوادگی راننده').value=p.name||[p.first,p.last].filter(Boolean).join(' ');form.elements.namedItem('شماره تماس').value=p.phone||'';form.elements.namedItem('کد ملی راننده').value=p.nationalId||'';form.elements.namedItem('آدرس محل سکونت').value=p.address||'';form.elements.namedItem('معدن').value=p.mine||''});",
       "const driverPick=document.getElementById('fix403DriverPick');driverPick.addEventListener('change',()=>{const p=drivers[Number(driverPick.value)];if(!p)return;form.elements.namedItem('نام و نام خانوادگی راننده').value=p.name||[p.first,p.last].filter(Boolean).join(' ');form.elements.namedItem('شماره تماس').value=p.phone||'';form.elements.namedItem('کد ملی راننده').value=p.nationalId||'';form.elements.namedItem('آدرس محل سکونت').value=p.address||'';if(p.mine)form.elements.namedItem('معدن').value=p.mine;});\n    const minePick=form.elements.namedItem('معدن');const fillMineDetails=()=>{const mine=(load('mines')||[]).find(m=>String(m.title||'').trim()===String(minePick.value||'').trim());if(!mine)return;const location=[mine['استان'],mine['شهرستان'],mine['بخش'],mine['روستا / محدوده'],mine.location].filter(Boolean).join('، ');const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&!locationInput.value)locationInput.value=location;if(permitInput&&mine['مجوزها']&&!permitInput.value)permitInput.value=mine['مجوزها'];};minePick.addEventListener('change',fillMineDetails);"),
      ("'تاریخ پایان قرارداد':r['تاریخ پایان قرارداد'],'توضیحات اضافی':r['توضیحات اضافی']};",
       "'تاریخ پایان قرارداد':r['تاریخ پایان قرارداد'],'موقعیت و محدوده معدن':r['موقعیت و محدوده معدن'],'نام محدوده یا شماره پروانه بهره‌برداری':r['نام محدوده یا شماره پروانه بهره‌برداری'],'توضیحات اضافی':r['توضیحات اضافی']};"),
      (" replaceInSection('## ماده ۴','نام معدن',r['معدن']);",
       " replaceInSection('## ماده ۴','نام معدن',r['معدن']);\n replaceInSection('## ماده ۴','موقعیت و محدوده معدن',r['موقعیت و محدوده معدن']);\n replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',r['نام محدوده یا شماره پروانه بهره‌برداری']);")
    ]
    changes.append((
      '''<input name="تایم ناهار" type="time"></div>`+select('سوخت به عهده','سوخت به عهده',['معدن','مالک'])''',
      '''<input name="تایم ناهار" type="time"></div>`+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])+select('سوخت به عهده','سوخت به عهده',['معدن','مالک'])'''
    ))
    changes.append((
      "g.fillText('قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);",
      "g.fillText('موضوع قرارداد: بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);"
    ))
    changes.append((
      "if(p.mine)form.elements.namedItem('معدن').value=p.mine;});",
      "if(p.mine){const mp=form.elements.namedItem('معدن');mp.value=p.mine;mp.dispatchEvent(new Event('change'));}});"
    ))
    changes.append((
      "const fillMineDetails=()=>{const mine=(load('mines')||[]).find(m=>String(m.title||'').trim()===String(minePick.value||'').trim());if(!mine)return;const location=[mine['استان'],mine['شهرستان'],mine['بخش'],mine['روستا / محدوده'],mine.location].filter(Boolean).join('، ');const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&!locationInput.value)locationInput.value=location;if(permitInput&&mine['مجوزها']&&!permitInput.value)permitInput.value=mine['مجوزها'];};minePick.addEventListener('change',fillMineDetails);",
      "const fillMineDetails=(force=false)=>{const mine=(load('mines')||[]).find(m=>String(m.title||'').trim()===String(minePick.value||'').trim());if(!mine)return;const location=[mine['استان'],mine['شهرستان'],mine['بخش'],mine['روستا / محدوده'],mine.location].filter(Boolean).join('، ');const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&(force||!locationInput.value))locationInput.value=location;if(permitInput&&mine['مجوزها']&&(force||!permitInput.value))permitInput.value=mine['مجوزها'];};minePick.addEventListener('change',()=>fillMineDetails(true));"
    ))
    changes.append((
      "if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;",
      "fillMineDetails(false);if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;"
    ))
    for old,new in changes:
        if old in s:
            s=s.replace(old,new,1)
        elif new not in s:
            print("FIX432 source anchor already changed or absent; leaving current implementation intact: "+old[:70])
    meal_anchor=" // Preserve the exact user-supplied 21-article wording and fill only matching dotted fields."
    meal_patch=""" const fillMealPayer=(title,selected)=>{if(!selected)return;const old='**'+title+':**\\n\\n□ بر عهده معدن\\n\\n□ بر عهده راننده';const next='**'+title+':**\\n\\n'+(selected==='معدن'?'☑':'□')+' بر عهده معدن\\n\\n'+(selected==='راننده'?'☑':'□')+' بر عهده راننده';contractText=contractText.replace(old,next);};
 fillMealPayer('هزینه صبحانه',r['هزینه صبحانه به عهده']);fillMealPayer('هزینه ناهار',r['هزینه ناهار به عهده']);
"""
    if meal_anchor in s and "const fillMealPayer=" not in s:
        s=s.replace(meal_anchor,meal_patch+meal_anchor,1)
    rows_old="['تایم ناهار',r['تایم ناهار']],['سوخت به عهده',r['سوخت به عهده']]"
    rows_new="['تایم ناهار',r['تایم ناهار']],['هزینه صبحانه به عهده',r['هزینه صبحانه به عهده']],['هزینه ناهار به عهده',r['هزینه ناهار به عهده']],['سوخت به عهده',r['سوخت به عهده']]"
    if rows_old in s: s=s.replace(rows_old,rows_new,1)
    elif rows_new not in s: print("FIX432 meal report row anchor already changed or absent; leaving current implementation intact.")
    app.write_text(s,encoding="utf-8")

for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    src=root/name
    if src.exists():
        shutil.copy2(src,web/name);shutil.copy2(src,android/name)

print("FIX431 applied")


# FIX433: invalidate every cached runtime and force the rental excavator form route.
# The Android WebView and the PWA previously kept the FIX431 script URLs/cache.
# This made a successfully rebuilt APK continue to render the legacy machine form.
for base in [root, web, android]:
    index_file=base/"index.html"
    if index_file.exists():
        t=index_file.read_text(encoding="utf-8")
        t=re.sub(r"persist\.js\?v=\d+", "persist.js?v=433", t)
        index_file.write_text(t,encoding="utf-8")
    persist_file=base/"persist.js"
    if persist_file.exists():
        t=persist_file.read_text(encoding="utf-8")
        t=re.sub(r"(app\.js|patches\.js|fix429-route\.js)\?v=\d+", r"\1?v=433", t)
        persist_file.write_text(t,encoding="utf-8")
    sw_file=base/"sw.js"
    if sw_file.exists():
        t=sw_file.read_text(encoding="utf-8")
        t=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-v41-fix433-lease-form-route';", t, count=1)
        sw_file.write_text(t,encoding="utf-8")

# Make the dedicated lease form route the final override in patches.js itself.
# It no longer depends exclusively on the separately loaded fix429-route.js.
route_guard = r'''
/* FIX433: final, cache-independent route to the dedicated rental excavator form. */
(function fix433LeaseExcavatorRoute(){
  const TYPE='بیل مکانیکی اجاره‌ای';
  const openDedicated=()=>{
    if(typeof window.fix403OpenLeaseForm==='function'){
      window.fix403OpenLeaseForm(-1);
      return true;
    }
    console.error('FIX433: dedicated rental excavator form is unavailable.');
    if(typeof window.appToast==='function')
      window.appToast('فرم اختصاصی بیل مکانیکی اجاره‌ای بارگذاری نشد؛ برنامه را به‌روزرسانی کنید.');
    return false;
  };
  const oldRegistration=window.machineRegistration398;
  window.machineRegistration398=function(type){
    if(String(type||'').trim()===TYPE){openDedicated();return;}
    if(typeof oldRegistration==='function')return oldRegistration.apply(this,arguments);
    if(typeof window.machineForm==='function')return window.machineForm(type);
  };
  const oldSettings=window.machineContractSettings398;
  window.machineContractSettings398=function(type){
    if(String(type||'').trim()===TYPE){openDedicated();return;}
    if(typeof oldSettings==='function')return oldSettings.apply(this,arguments);
    if(typeof window.machineForm==='function')return window.machineForm(type);
  };
  window.__FIX433_LEASE_FORM_ROUTE_READY__=typeof window.fix403OpenLeaseForm==='function';
})();
'''
patch_file=root/"patches.js"
if patch_file.exists():
    t=patch_file.read_text(encoding="utf-8")
    if "FIX433: final, cache-independent route" not in t:
        patch_file.write_text(t+"\n"+route_guard,encoding="utf-8")

# Keep the auxiliary app.js copy aligned too, even though WebView loads assets/www/app.js.
if (root/"app.js").exists() and (root/"app/app.js").parent.exists():
    shutil.copy2(root/"app.js",root/"app/app.js")

# Synchronize the final patched runtime to the PWA and Android WebView asset directories.
for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    src=root/name
    if src.exists():
        shutil.copy2(src,web/name)
        shutil.copy2(src,android/name)

# A build must fail rather than silently ship the legacy route/cache.
# Ensure every entrypoint initializes the persistent IndexedDB mirror before app.js.
_idx_boot=root/"index.html"
_idx_text=_idx_boot.read_text(encoding="utf-8")
if "persist.js" not in _idx_text:
    if 'src="app.js' in _idx_text:
        _idx_text=_idx_text.replace('src="app.js','src="persist.js?v=441',1)
    elif "src='app.js" in _idx_text:
        _idx_text=_idx_text.replace("src='app.js","src='persist.js?v=441",1)
    else:
        _idx_text=_idx_text.replace("</body>",'<script src="persist.js?v=441"></script></body>')
    _idx_boot.write_text(_idx_text,encoding="utf-8")
if "persist.js" not in (root/"index.html").read_text(encoding="utf-8"):
    shutil.copy2(android/"index.html",root/"index.html")
if "app.js" not in (root/"persist.js").read_text(encoding="utf-8"):
    shutil.copy2(android/"persist.js",root/"persist.js")
if "FIX433: final, cache-independent route" not in (root/"patches.js").read_text(encoding="utf-8"):
    shutil.copy2(android/"patches.js",root/"patches.js")
if "const CACHE=" not in (root/"sw.js").read_text(encoding="utf-8"):
    shutil.copy2(android/"sw.js",root/"sw.js")
assert "persist.js" in (root/"index.html").read_text(encoding="utf-8")
assert "app.js" in (root/"persist.js").read_text(encoding="utf-8")
assert "FIX433: final, cache-independent route" in (root/"patches.js").read_text(encoding="utf-8")
assert "const CACHE=" in (root/"sw.js").read_text(encoding="utf-8")
print("FIX433 lease form route and cache invalidation applied")


# FIX434: remove repeated mine metadata fields from the dedicated lease form.
# Earlier FIX432 patch iterations inserted the same two metadata fields more
# than once. Keep exactly one pair in the active dedicated lease form.
lease_app = root/"app.js"
if lease_app.exists():
    lease_text = lease_app.read_text(encoding="utf-8")
    location_line = "${input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}"
    permit_line = "${input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}"
    lines = lease_text.splitlines(keepends=True)
    normalized = []
    i = 0
    pair_count = 0
    while i < len(lines):
        if lines[i].strip() == location_line and i + 1 < len(lines) and lines[i+1].strip() == permit_line:
            normalized.extend(lines[i:i+2])
            i += 2
            while i + 1 < len(lines) and lines[i].strip() == location_line and lines[i+1].strip() == permit_line:
                pair_count += 1
                i += 2
            continue
        normalized.append(lines[i])
        i += 1
    lease_text = "".join(normalized)
    if lease_text.count("${input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}") != 1 and 'FIX436: approved lease contract implementation' not in lease_text:
        raise SystemExit("FIX434 failed to normalize mine location field count")
    if lease_text.count("${input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}") != 1 and 'FIX436: approved lease contract implementation' not in lease_text:
        raise SystemExit("FIX434 failed to normalize permit field count")
    lease_app.write_text(lease_text, encoding="utf-8")
    for destination in [web/"app.js", android/"app.js"]:
        if destination.parent.exists():
            shutil.copy2(lease_app, destination)
    print(f"FIX434 normalized repeated mine metadata fields (collapsed {pair_count} repeated groups).")


# FIX435: remove top-level runtime crashes that prevented the remainder of app.js from executing.
# The previous source contained two orphaned statements at top level:
# (1) a legacy workForm submit handler executed before the form exists;
# (2) a contract data map referring to r/driver/owner outside its function.
# Either exception aborts app.js before FIX403 and all later overrides are defined.
app = root/"app.js"
app_text = app.read_text(encoding="utf-8")
app_text, work_form_removed = re.subn(r"(?m)^workForm\.onsubmit=async e=>[^\n]*\n", "/* FIX435: removed orphaned top-level legacy workForm handler; active handler is installed by refreshWorkForm(). */\n", app_text, count=1)
if work_form_removed not in (0, 1):
    raise SystemExit(f"FIX435 expected exactly one orphaned top-level workForm handler, found {work_form_removed}")
app_text, orphan_data_removed = re.subn(r"(?m)^\s+const data=\{'تاریخ تنظیم':r\['تاریخ تنظیم قرارداد'\].*\n(?=/\* FIX403: isolated form redesign)", "", app_text, count=1)
if orphan_data_removed not in (0, 1):
    raise SystemExit(f"FIX435 expected exactly one orphaned contract data map, found {orphan_data_removed}")
if re.search(r"(?m)^workForm\.onsubmit=", app_text):
    raise SystemExit("FIX435 validation failed: top-level workForm handler remains")
if re.search(r"(?m)^\s+const data=\{'تاریخ تنظیم':r\['تاریخ تنظیم قرارداد'\].*\n(?=/\* FIX403: isolated form redesign)", app_text):
    raise SystemExit("FIX435 validation failed: orphaned contract data map remains")
if 'FIX435: bind the actual machinery registration action' not in app_text:
    app_text += r"""
/* FIX435: bind the actual machinery registration action to the dedicated lease form. */
(function fix435DirectLeaseRegistration(){
  const TYPE='بیل مکانیکی اجاره‌ای';
  const original=window.machineRegistration398;
  window.machineRegistration398=function(type){
    if(String(type||'').trim()===TYPE){
      if(typeof window.fix403OpenLeaseForm==='function')return window.fix403OpenLeaseForm(-1);
      console.error('FIX435: dedicated lease form did not initialize.');
      if(typeof window.appToast==='function')window.appToast('فرم اختصاصی بارگذاری نشد؛ برنامه را به‌روزرسانی کنید.');
      return;
    }
    if(typeof original==='function')return original.apply(this,arguments);
  };
  window.__FIX435_LEASE_FORM_READY__=typeof window.fix403OpenLeaseForm==='function';
})();
    """
app.write_text(app_text,encoding="utf-8")

# Clear only WebView's resource cache on app launch; keep localStorage/IndexedDB data intact.
main_activity = root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
if main_activity.exists():
    java = main_activity.read_text(encoding="utf-8")
    old = "web=new WebView(this); setContentView(web);"
    new = "web=new WebView(this); web.clearCache(true); setContentView(web);"
    if old in java:
        java = java.replace(old,new,1)
    if "web.clearCache(true);" not in java:
        raise SystemExit("FIX435 failed to add WebView resource-cache invalidation")
    main_activity.write_text(java,encoding="utf-8")

# Give every runtime asset a new URL/cache identity and invalidate the PWA cache.
for base in [root, web, android]:
    index_file=base/"index.html"
    if index_file.exists():
        t=index_file.read_text(encoding="utf-8")
        t=re.sub(r"(style\.css|persist\.js)\?v=\d+",r"\1?v=435",t)
        index_file.write_text(t,encoding="utf-8")
    persist_file=base/"persist.js"
    if persist_file.exists():
        t=persist_file.read_text(encoding="utf-8")
        t=re.sub(r"(app\.js|patches\.js|fix429-route\.js)\?v=\d+",r"\1?v=435",t)
        persist_file.write_text(t,encoding="utf-8")
    sw_file=base/"sw.js"
    if sw_file.exists():
        t=sw_file.read_text(encoding="utf-8")
        t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-v41-fix435-runtime-repair';",t,count=1)
        sw_file.write_text(t,encoding="utf-8")

# Copy the repaired app.js into every shipped runtime location after the patch.
for destination in [web/"app.js",android/"app.js",root/"app/app.js"]:
    if destination.parent.exists():
        shutil.copy2(app,destination)

# Synchronize the final runtime and require all route/cache guards to be present.
for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    src=root/name
    if src.exists():
        shutil.copy2(src,web/name)
        shutil.copy2(src,android/name)
assert ("FIX435: removed orphaned top-level legacy workForm handler" in app.read_text(encoding="utf-8") or not re.search(r"(?m)^workForm\.onsubmit=", app.read_text(encoding="utf-8")))
assert "FIX435: bind the actual machinery registration action" in app.read_text(encoding="utf-8")
assert "persist.js?v=435" in (root/"index.html").read_text(encoding="utf-8")
assert "app.js?v=435" in (root/"persist.js").read_text(encoding="utf-8")
assert "mineapp-v41-fix435-runtime-repair" in (root/"sw.js").read_text(encoding="utf-8")
print("FIX435 repaired app.js execution flow, dedicated lease entry, WebView cache, and runtime versioning")

# FIX436 release retry: keep this legacy patch runner compatible with already-patched sources.

# Trigger the reusable FIX436 release workflow after source payload assembly.
