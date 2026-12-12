from pathlib import Path
import re, shutil

root=Path(".")
web=root/"WEB_VERSION"
android=root/"app/src/main/assets/www"
for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    src=root/name
    if not src.exists(): src=web/name
    if src.exists():
        shutil.copy2(src,web/name)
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
            t=p.read_text(encoding="utf-8").replace("v=429","v=431").replace("v=430","v=431")
            if t!=p.read_text(encoding="utf-8"): p.write_text(t,encoding="utf-8")
    p=base/"sw.js"
    if p.exists():
        t=p.read_text(encoding="utf-8")
        t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-v40-fix431-synchronized-assets';",t,count=1)
        if t!=p.read_text(encoding="utf-8"): p.write_text(t,encoding="utf-8")

for name in ["app.js","index.html","style.css","patches.js","persist.js","sw.js","fix429-route.js","manifest.json"]:
    src=root/name
    if src.exists():
        shutil.copy2(src,web/name);shutil.copy2(src,android/name)

print("FIX431 applied")
