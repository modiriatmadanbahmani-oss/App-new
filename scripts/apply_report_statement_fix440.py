from pathlib import Path
import hashlib
root=Path('.')
files=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in files:
 s=p.read_text(encoding='utf-8')
 s=s.replace('*/'+chr(92)+'n  window.fix383PrintReport=function(){','*/ window.fix383PrintReport=function(){',1)
 if '/* FIX440: corrected driver period dates and A4 statement fields */' in s: continue
 def rep(old,new,label):
  nonlocal_dummy=None
  global s
  if old not in s: raise SystemExit(f'{label} anchor missing in {p}')
  s=s.replace(old,new,1)
 rep("""    $('dprStartDate').value=mt?`${mt[1]}/${mt[2]}/01`:today;
    $('dprEndDate').value=today;
    if(typeof fix163Calendar==='function'){fix163Calendar($('dprStartDate'));fix163Calendar($('dprEndDate'));}
""","""    const fa440=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
    $('dprStartDate').value=fa440(mt?`${mt[1]}/${mt[2]}/01`:today);
    $('dprEndDate').value=fa440(today);
    if(typeof fix163Calendar==='function'){fix163Calendar($('dprStartDate'));fix163Calendar($('dprEndDate'));}
    for(const el of [$('dprStartDate'),$('dprEndDate')])if(el&&!el.dataset.fix440FaDigits){el.dataset.fix440FaDigits='1';const normalize=()=>{el.value=fa440(el.value)};['input','change','blur'].forEach(ev=>el.addEventListener(ev,normalize));setTimeout(normalize,0);}
""",'Jalali date fields')
 rep("""      const rate=num(first(contract,['مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعت','مبلغ توافق','مبلغ قرارداد','مبلغ توافقی']));
      const unit=first(contract,['نوع توافق (ساعتی / تناژ / سرویس)','نوع توافق'])||firstRecord['نوع توافق']||'ساعتی';
""","""      const rate=num(first(contract,['مبلغ توافقی هر ساعت (تومان)','مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار','مبلغ توافقی ساعتی','مبلغ توافقی ساعتی (تومان)','مبلغ توافقی ساعت','مبلغ توافق','مبلغ قرارداد','مبلغ توافقی ماهانه','مبلغ توافقی روزانه','مبلغ توافقی']));
      const unit=first(contract,['نوع توافق (ساعتی / تناژ / سرویس)','نوع توافق','نوع توافق مالی','نوع توافق (ماهانه / روزانه / ساعتی)'])||(first(contract,['مبلغ توافقی هر ساعت (تومان)','مبلغ توافق ساعت کار','مبلغ توافقی ساعت کار'])?'ساعتی':'—');
""",'Contract agreement and rate')
 rep("""      const machineLabel=machine||g.machine||contractMatch?.type||'ماشین‌آلات';
      const rangeLabel=`از تاریخ ${start||records[0]?.['تاریخ']||'—'} تا تاریخ ${end||records[records.length-1]?.['تاریخ']||'—'}`;
""","""      const machineRaw=machine||g.machine||contractMatch?.type||'ماشین‌آلات';
      const machineLabel=/^بیل مکانیکی اجاره.?ای$/.test(clean(machineRaw))?'بیل مکانیکی اجاره‌ای همراه با اپراتور':machineRaw;
      const nationalId=first(contract,['کد ملی راننده','کد ملی'])||first(firstRecord,['کد ملی راننده','کد ملی'])||'—';
      const rangeLabel=`از تاریخ ${start||records[0]?.['تاریخ']||'—'} تا تاریخ ${end||records[records.length-1]?.['تاریخ']||'—'}`;
""",'Machine title and national ID')
 rep("""      return `<section class="statement">
        <header><h1>سامانه مدیریت هوشمند معادن</h1><div class="brand">گروه معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||'')}</div><div>${esc(rangeLabel)}</div></header>
        <h2>۱. مشخصات پروژه</h2>
        <div class="info project-info"><span>معدن / پروژه: ${esc(project)}</span><span>کارفرمایان: ${esc(employers.join('، '))}</span><span>تاریخ شروع پروژه / قرارداد: ${esc(first(contract,['تاریخ شروع به کار','تاریخ شروع','تاریخ قرارداد'])||'—')}</span><span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span></div>
        <h2>۲. مشخصات راننده بیل</h2>
        <div class="info driver-info"><span>نام و نام خانوادگی راننده: آقای ${esc(name)}</span><span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>
        <h2>۳. گزارش کارکرد و هزینه</h2>
        <div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>
        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی هر ساعت: ${fa(rate)} تومان</div>
""","""      return `<section class="statement">
        <header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||'')}</div><div>${esc(rangeLabel)}</div></header>
        <h2>۱. مشخصات پروژه</h2>
        <div class="info project-info"><span>معدن / پروژه: ${esc(project)}</span><span>کارفرمایان: ${esc(employers.join('، '))}</span><span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span></div>
        <h2>۲. مشخصات راننده بیل</h2>
        <div class="info driver-info"><span>نام و نام خانوادگی راننده: آقای ${esc(name)}</span><span>کد ملی راننده: ${esc(nationalId)}</span><span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>
        <h2>۳. گزارش کارکرد و هزینه</h2>
        <div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>
        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی${unit==='ساعتی'?' هر ساعت':unit==='روزانه'?' روزانه':unit==='ماهانه'?' ماهانه':''}: ${fa(rate)} تومان</div>
""",'A4 report content')
 rep(""".brand{font-size:12pt;font-weight:bold;margin:-1mm 0 2mm;color:#f5e6b4}""",""".brand{font-size:15pt;font-weight:bold;margin:0 0 2mm;color:#f5e6b4}""",'Organization heading style')
 rep("""footer{position:absolute;bottom:8mm;left:10mm;right:10mm;text-align:center;color:#65717b;font-size:8pt}""","""footer{position:absolute;bottom:5mm;left:10mm;right:10mm;text-align:center;color:#65717b;font-size:6.5pt}""",'Footer style')
 rep("""<footer>تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}))}</footer>""","""<footer>سامانه مدیریت هوشمند معادن · تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}))}</footer>""",'Footer title')
 s=s.replace('  window.fix383PrintReport=function(){','  /* FIX440: corrected driver period dates and A4 statement fields */\n  window.fix383PrintReport=function(){',1)
 p.write_text(s,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
if len(set(hashes))!=1: raise SystemExit('FIX440 runtime mirrors differ')
print('FIX440 applied to all three patches.js mirrors.')
