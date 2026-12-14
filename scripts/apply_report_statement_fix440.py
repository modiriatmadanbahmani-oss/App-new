from pathlib import Path
import hashlib, re
root=Path('.')
files=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in files:
 s=p.read_text(encoding='utf-8')
 bad='/* FIX440: corrected driver period dates and A4 statement fields */'
 if bad in s:
  a=s.find(bad); b=s.find('window.fix383PrintReport=function(){',a)
  if b>=0:s=s[:a]+s[b:]
 if 'const fa440=' in s:
  p.write_text(s,encoding='utf-8'); continue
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

 p.write_text(s,encoding='utf-8')
hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
if len(set(hashes))!=1: raise SystemExit('FIX440 runtime mirrors differ')
print('FIX440 applied to all three patches.js mirrors.')


# FIX441 report layout override
# Apply the user's final requested report layout after the base FIX440 transformation.
from pathlib import Path as _Fix441Path
import hashlib as _Fix441Hash
_fix441_files=[_Fix441Path('patches.js'),_Fix441Path('WEB_VERSION/patches.js'),_Fix441Path('app/src/main/assets/www/patches.js')]
for _fix441_p in _fix441_files:
    _fix441_s=_fix441_p.read_text(encoding='utf-8')
    _fix441_repls=[
      ('<header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div>صورت‌حساب کارکرد ${esc(machineLabel)} | ${esc(g.month||\'\')}</div><div>${esc(rangeLabel)}</div></header>',
       '<header><div class="brand">سامانه هوشمند مدیریت معادن</div></header>'),
      ('<span>شرح فعالیت پروژه: کارکرد ${esc(machineLabel)} در بازه ${esc(rangeLabel)}</span>',
       '<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span>'),
      ('<div class="info">مجموع ساعات کارکرد: ${esc(totalHours)}</div>\n        <div class="info">نوع توافق: ${esc(unit)} | نرخ توافقی${unit===\'ساعتی\'?\' هر ساعت\':unit===\'روزانه\'?\' روزانه\':unit===\'ماهانه\'?\' ماهانه\':\'\'}: ${fa(rate)} تومان</div>',
       '<div class="info">شرح کارکرد ${esc(rangeLabel)}</div>\n        <div class="info">کل ساعات کارکرد: ${esc(totalHours)}</div>\n        <div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'),
      ('<footer>سامانه مدیریت هوشمند معادن · تاریخ تنظیم صورت‌حساب: ${esc(new Date().toLocaleDateString(\'fa-IR\',{timeZone:\'Asia/Tehran\'}))}</footer>',''),
      ('<title>صورت‌حساب کارکرد راننده</title>','<title>گزارش کارکرد راننده</title>'),
      ('header{height:27mm;background:#19364f;color:#fff;border-radius:4mm;text-align:center;padding:5mm 3mm;margin-bottom:6mm}',
       'header{height:20mm;background:#19364f;color:#fff;border-radius:4mm;text-align:center;padding:4mm 3mm;margin-bottom:6mm}'),
      ('.brand{font-size:15pt;font-weight:bold;margin:0 0 2mm;color:#f5e6b4}',
       '.brand{font-size:17pt;font-weight:bold;margin:0;color:#f5e6b4}')
    ]
    for _fix441_old,_fix441_new in _fix441_repls:
        if _fix441_old in _fix441_s:
            _fix441_s=_fix441_s.replace(_fix441_old,_fix441_new,1)
        elif _fix441_new not in _fix441_s and _fix441_old.startswith('<header>'):
            import re as _fix441_re
            _fix441_s,n=_fix441_re.subn(r'<header>.*?</header>',_fix441_new,_fix441_s,count=1,flags=_fix441_re.S)
            if n!=1: raise SystemExit(f'FIX441 could not locate report header in {_fix441_p}')
    _fix441_p.write_text(_fix441_s,encoding='utf-8')
_fix441_hashes=[_Fix441Hash.sha256(_fix441_p.read_bytes()).hexdigest() for _fix441_p in _fix441_files]
if len(set(_fix441_hashes))!=1:
    raise SystemExit('FIX441 Android/web/root patches.js mirrors differ')
print('FIX441 requested header, project description, work summary order and footer removal applied.')


# FIX442: restore the organization/system two-line letterhead and signature fields.
from pathlib import Path as _Fix442Path
import hashlib as _Fix442Hash
_fix442_files=[_Fix442Path('patches.js'),_Fix442Path('WEB_VERSION/patches.js'),_Fix442Path('app/src/main/assets/www/patches.js')]
for _fix442_p in _fix442_files:
    _fix442_s=_fix442_p.read_text(encoding='utf-8')
    import re as _fix442_re
    _fix442_new='<header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div class="subbrand">سامانه هوشمند مدیریت معادن</div></header>'
    _fix442_s,_fix442_n=_fix442_re.subn(r'<header>.*?</header>',_fix442_new,_fix442_s,count=1,flags=_fix442_re.S)
    if _fix442_n!=1: raise SystemExit(f'FIX442 letterhead block missing in {_fix442_p}')
    _fix442_header_old='<section><h2>گزارش کارکرد راننده‌ها</h2>'
    _fix442_header_new='<section><div class="letterhead"><strong>گروه صنعتی و معدنی گوهر زمین ایران</strong><span>سامانه هوشمند مدیریت معادن</span></div><h2>گزارش کارکرد راننده‌ها</h2>'
    if _fix442_header_old not in _fix442_s: raise SystemExit(f'FIX442 driver report header anchor missing in {_fix442_p}')
    _fix442_s=_fix442_s.replace(_fix442_header_old,_fix442_header_new,1)
    _fix442_sign_old='<div class="signature">امضاء مدیریت معدن: ........................................</div>'
    _fix442_sign_new='<div class="signature-grid"><div class="signature-box"><strong>امضای راننده</strong><div class="signature-space"></div></div><div class="signature-box"><strong>امضای کارفرما</strong><div class="signature-space"></div></div></div>'
    if _fix442_sign_old not in _fix442_s: raise SystemExit(f'FIX442 signature anchor missing in {_fix442_p}')
    _fix442_s=_fix442_s.replace(_fix442_sign_old,_fix442_sign_new,1)
    _fix442_css_anchor='.brand{font-size:17pt;font-weight:bold;margin:0;color:#f5e6b4}'
    _fix442_css_new='.brand{font-size:15pt;font-weight:bold;margin:0 0 1mm;color:#f5e6b4}.subbrand{font-size:11pt;font-weight:bold;color:#f5e6b4;margin-top:1mm}.signature-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:5mm;margin-top:3mm;page-break-inside:avoid}.signature-box{border:1px solid #9aa5ad;border-radius:2mm;padding:2mm;text-align:center;min-height:24mm;font-size:8.5pt}.signature-space{height:13mm}.signature-box span{font-size:7.5pt}.letterhead{text-align:center;border-bottom:1px solid #333;padding:2mm;margin-bottom:4mm}.letterhead strong,.letterhead span{display:block}.letterhead strong{font-size:14pt}.letterhead span{font-size:10pt}'
    if _fix442_css_anchor in _fix442_s:
        _fix442_s=_fix442_s.replace(_fix442_css_anchor,_fix442_css_new,1)
    else:
        _fix442_s=_fix442_s.replace('</style>',_fix442_css_new+'</style>',1)
    _fix442_p.write_text(_fix442_s,encoding='utf-8')
_fix442_hashes=[_Fix442Hash.sha256(_fix442_p.read_bytes()).hexdigest() for _fix442_p in _fix442_files]
if len(set(_fix442_hashes))!=1:
    raise SystemExit('FIX442 Android/web/root patches.js mirrors differ')
print('FIX442 two-line letterhead and driver and employer signature fields restored.')
