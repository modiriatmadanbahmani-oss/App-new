from pathlib import Path
import hashlib,re
files=[Path("app.js"),Path("WEB_VERSION/app.js"),Path("app/src/main/assets/www/app.js")]
pattern=re.compile(r"workForm\.onsubmit=async e=>\{.*?driverWorkPage\(\)\}\}",re.S)
replacement="""workForm.onsubmit=async e=>{
  e.preventDefault();
  const form=e.currentTarget;
  const saveButton=form.querySelector('button.save');
  if(saveButton){saveButton.disabled=true;saveButton.dataset.oldText=saveButton.textContent;saveButton.textContent='در حال ذخیره...';}
  try{
    const r=Object.fromEntries(new FormData(form));
    r['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||'';
    r['کسر صبحانه اعمال شود']=document.getElementById('applyBreakfastDeduction')?.checked?'بله':'خیر';
    r['کسر ناهار اعمال شود']=document.getElementById('applyLunchDeduction')?.checked?'بله':'خیر';
    const unit=String(r['نوع توافق']||'');
    const rate=driverNumeric(r['مبلغ قرارداد']);
    const mins=driverWorkMinutes(r);
    if(!r['نام راننده']){appToast('ابتدا راننده را انتخاب کنید.');return;}
    if(!r['شروع']||!r['پایان']){appToast('ساعت شروع و پایان کار را وارد کنید.');return;}
    if(unit.includes('ساعتی')&&rate<=0){appToast('مبلغ توافق ساعتی در قرارداد این راننده ثبت نشده است؛ ابتدا قرارداد ماشین‌آلات را اصلاح کنید.');return;}
    if(mins<=0&&!String(r['مرخصی']||'').trim()){appToast('کارکرد خالص صفر است؛ ساعت‌ها و زمان‌های کسرشده را بررسی کنید.');return;}
    r['کارکرد خالص (دقیقه)']=mins;
    r['کارکرد خالص']=Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه';
    r['مبلغ کارکرد برآوردی']=unit.includes('ساعتی')?Math.round(mins/60*rate):driverNumeric(r['مبلغ کارکرد برآوردی']);
    r._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
    const key='records:کارکرد راننده‌ها';
    const rows=load(key);
    if(!Array.isArray(rows))throw new Error('ساختار سوابق کارکرد معتبر نیست');
    rows.unshift(r);
    localStorage.setItem(key,JSON.stringify(rows));
    appToast('کارکرد راننده با موفقیت ذخیره شد.');
    driverWorkPage();
  }catch(err){
    console.error('FIX505 save driver work failed',err);
    appToast('ذخیره کارکرد ناموفق بود: '+(err?.message||'خطای نامشخص'));
  }finally{
    if(saveButton&&saveButton.isConnected){saveButton.disabled=false;saveButton.textContent=saveButton.dataset.oldText||'ذخیره کارکرد';}
  }
}}"""
for p in files:
 if not p.is_file(): raise SystemExit(f"missing {p}")
 s=p.read_text(encoding="utf-8")
 matches=list(pattern.finditer(s))
 if not matches: raise SystemExit(f"{p}: no driver work save handler found")
 # Older historical override remains earlier in the file; replace only the last, active handler.
 active=matches[-1]
 s=s[:active.start()]+replacement+s[active.end():]
 p.write_text(s,encoding="utf-8")
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
if len(set(hashes))!=1: raise SystemExit("runtime mirror mismatch after FIX505")
print("FIX505 OK: replaced duplicated save validation with a single guarded submit handler; preserves meal toggles and records.")
