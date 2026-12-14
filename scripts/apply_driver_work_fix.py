from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parent.parent
JS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
CSS=[ROOT/'style.css',ROOT/'WEB_VERSION/style.css',ROOT/'app/src/main/assets/www/style.css']
old="amount:c['مبلغ توافق']||c['مبلغ توافقی']||c['مبلغ توافقی ساعت کار']||c['مبلغ توافقی ساعتی']||c['مبلغ توافقی ماهانه']||c['مبلغ توافقی']||c['مبلغ قرارداد']||''"
new="amount:c['مبلغ توافقی هر ساعت (تومان)']||c['مبلغ توافقی ساعت کار']||c['مبلغ توافقی ساعتی']||c['مبلغ توافقی ساعتی (تومان)']||c['مبلغ توافقی']||c['مبلغ توافق']||c['مبلغ قرارداد']||c['مبلغ توافقی ماهانه']||''"
for p in JS:
 s=p.read_text(encoding='utf-8')
 if old in s:s=s.replace(old,new)
 elif new not in s:raise SystemExit('Missing hourly contract amount mapping: '+str(p))
 s=s.replace("unit:c['نوع توافق (ساعتی / تناژ / سرویس)']||((type==='بیل مکانیکی معدن')?'ماهانه':'ساعتی')","unit:c['نوع توافق (ساعتی / تناژ / سرویس)']||c['نوع توافق']||((type==='بیل مکانیکی معدن')?'ماهانه':'ساعتی')")
 s=s.replace("let mins=driverWorkMinutes(r),unit=r['نوع توافق']||'',rate=driverNumeric(r['مبلغ قرارداد']),pay=unit.includes('ساعتی')?Math.round(mins/60*rate):driverNumeric(r['مبلغ کارکرد برآوردی']);","let mins=driverWorkMinutes(r),unit=r['نوع توافق']||'',rate=driverNumeric(r['مبلغ قرارداد']),pay=unit.includes('ساعتی')?Math.round(mins/60*rate):driverNumeric(r['مبلغ کارکرد برآوردی']);if(unit.includes('ساعتی')&&rate<=0){appToast('مبلغ توافق ساعتی در قرارداد این راننده ثبت نشده است؛ ابتدا قرارداد ماشین‌آلات را اصلاح کنید.');return}if(mins<=0&&!String(r['مرخصی']||'').trim()){appToast('ساعت شروع و پایان را بررسی کنید؛ کارکرد خالص صفر است.');return}")
 p.write_text(s,encoding='utf-8')
needle='function driverWorkPage(){view.innerHTML=`<div class="page"><button class="back" onclick="renderHome()">بازگشت</button><h2>کارکرد راننده‌ها</h2>'
rep='function driverWorkPage(){view.innerHTML=`<div class="page driverWorkPage"><button class="back" onclick="renderHome()">بازگشت</button><h2>کارکرد راننده‌ها</h2>'
for p in JS:
 s=p.read_text(encoding='utf-8')
 if needle not in s:raise SystemExit('Active driverWorkPage anchor missing: '+str(p))
 p.write_text(s.replace(needle,rep,1),encoding='utf-8')
css='''/* FIX437 driver work page scroll and footer clearance */
#view:has(.driverWorkPage){display:block!important;overflow-y:auto!important;overflow-x:hidden!important;min-height:0!important;overscroll-behavior:contain!important;-webkit-overflow-scrolling:touch!important;scroll-padding-bottom:calc(120px + env(safe-area-inset-bottom))!important}
#view:has(.driverWorkPage)>.driverWorkPage{display:block!important;flex:0 0 auto!important;width:100%!important;height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;padding-bottom:calc(135px + env(safe-area-inset-bottom))!important}
#view:has(.driverWorkPage) #workFormHost,#view:has(.driverWorkPage) #workForm{overflow:visible!important;min-height:0!important;height:auto!important}
#view:has(.driverWorkPage) #workForm .save{display:block!important;position:relative!important;z-index:2!important;margin:18px 0 28px!important;min-height:54px!important}
#view:has(.driverWorkPage) #workDetails{padding-bottom:8px!important}
'''
for p in CSS:
 s=p.read_text(encoding='utf-8')
 if 'FIX437 driver work page scroll and footer clearance' not in s:p.write_text(s+'\n'+css,encoding='utf-8')
for group in [JS,CSS]:
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in group})!=1:raise SystemExit('Runtime mirrors are not synchronized')
print('FIX437 passed: contract hourly amount aliases, positive-rate guard, net-work guard, independent page scrolling and footer clearance.')
