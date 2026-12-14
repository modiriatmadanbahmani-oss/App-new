from pathlib import Path
import hashlib, re
root=Path('.')
files=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
for p in files:
 s=p.read_text(encoding='utf-8')
 # Remove a malformed signature block accidentally injected into the generic reportPrint().
 # The generic printer already has its own footer; signatures belong only to the A4 driver statement.
 s, _fix443_removed = re.subn(
  r"html\+=fix163ReportFooter\(\)\+'<h2>۵\. تأیید و امضا</h2>[\s\S]*?</div></body></html>';",
  "html+=fix163ReportFooter()+'</body></html>';",
  s, count=1
 )
 # Repair the pre-existing multiline HTML fragment: a single-quoted JS string
 # cannot contain raw line breaks. This fragment belongs to the A4 driver print.
 _bad_start="html+=fix163ReportFooter()+'<h2>۵. تأیید و امضا</h2>\\n"
 _good_start="html+=fix163ReportFooter()+\`<h2>۵. تأیید و امضا</h2>\\n"
 if _bad_start in s:
  s=s.replace(_bad_start,_good_start,1)
  _bad_end="        </div></body></html>';if(window.MinePrint?.printHtml)"
  _good_end="        </div></body></html>\`;if(window.MinePrint?.printHtml)"
  if _bad_end not in s: raise SystemExit(f'FIX443 signature HTML closing anchor missing in {p}')
  s=s.replace(_bad_end,_good_end,1)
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



# FIX444: patch the LAST active A4 driver printer definition, not an earlier shadowed copy.
from pathlib import Path as _Fix444Path
import hashlib as _Fix444Hash
_fix444_files=[_Fix444Path('patches.js'),_Fix444Path('WEB_VERSION/patches.js'),_Fix444Path('app/src/main/assets/www/patches.js')]
for _fix444_p in _fix444_files:
    _fix444_s=_fix444_p.read_text(encoding='utf-8')
    _fix444_start=_fix444_s.rfind('window.fix383PrintReport=function(){')
    if _fix444_start<0:
        raise SystemExit(f'FIX444 active driver printer not found in {_fix444_p}')
    _fix444_end=_fix444_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix444_start)
    if _fix444_end<0:
        raise SystemExit(f'FIX444 active driver printer end marker not found in {_fix444_p}')
    _fix444_block=_fix444_s[_fix444_start:_fix444_end]
    _fix444_repls=[
      ('<header><div class="brand">سامانه هوشمند مدیریت معادن</div></header>',
       '<header><div class="brand">گروه صنعتی و معدنی گوهر زمین ایران</div><div class="subbrand">سامانه هوشمند مدیریت معادن</div></header>'),
      ('<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span>',
       '<span>شرح فعالیت پروژه: خاک‌برداری و پیکورزنی سنگ</span><span>بازه فعالیت پروژه: ${esc(rangeLabel)}</span>'),
      ('<div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>',
       '<div class="info">نوع توافق: ${esc(unit)}</div><div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'),
      ('''        <h2>۵. تایید و امضا</h2>
        <div class="signatures"><div>کارفرما: مهندس داداشی<i></i>امضا</div><div>کارفرما: مهندس نوری<i></i>امضا</div><div>کارفرما: مهندس بهمنی<i></i>امضا</div><div>راننده بیل: آقای ${esc(name)}<i></i>امضا</div></div>
        
      <h2>۵. تأیید و امضا</h2><div class="signature-grid"><div class="signature-box"><strong>امضای راننده</strong><div class="signature-space"></div><span>نام و تاریخ: ....................</span></div><div class="signature-box"><strong>امضای کارفرما</strong><div class="signature-space"></div><span>نام و تاریخ: ....................</span></div></div></section>''',
       '''        <h2>۵. تأیید و امضا</h2>
        <div class="signature-grid"><div class="signature-box"><strong>امضای راننده</strong><div class="signature-space"></div></div><div class="signature-box"><strong>امضای کارفرما</strong><div class="signature-space"></div></div></div></section>''')
    ]
    for _old,_new in _fix444_repls:
        if _old in _fix444_block:
            _fix444_block=_fix444_block.replace(_old,_new,1)
        elif _new in _fix444_block:
            pass
        else:
            raise SystemExit(f'FIX444 expected active printer fragment missing in {_fix444_p}: {_old[:90]}')
    _fix444_s=_fix444_s[:_fix444_start]+_fix444_block+_fix444_s[_fix444_end:]
    _fix444_p.write_text(_fix444_s,encoding='utf-8')
_fix444_hashes=[_Fix444Hash.sha256(p.read_bytes()).hexdigest() for p in _fix444_files]
if len(set(_fix444_hashes))!=1:
    raise SystemExit('FIX444 Android/web/root patches.js mirrors differ')
print('FIX444 applied to the active A4 driver printer: two-line header, project dates, agreement type, and only two signatures.')


# FIX445: keep agreement type with driver/contract details so the work summary has the exact requested order.
from pathlib import Path as _Fix445Path
import hashlib as _Fix445Hash
_fix445_files=[_Fix445Path('patches.js'),_Fix445Path('WEB_VERSION/patches.js'),_Fix445Path('app/src/main/assets/www/patches.js')]
for _fix445_p in _fix445_files:
    _fix445_s=_fix445_p.read_text(encoding='utf-8')
    _fix445_start=_fix445_s.rfind('window.fix383PrintReport=function(){')
    _fix445_end=_fix445_s.find('  // Deliberately do not wrap or replace window.fix383SaveJpg.',_fix445_start)
    if _fix445_start<0 or _fix445_end<0: raise SystemExit(f'FIX445 active A4 printer missing in {_fix445_p}')
    _fix445_block=_fix445_s[_fix445_start:_fix445_end]
    _fix445_old='<span>نوع ماشین‌آلات: ${esc(machineLabel)}</span></div>'
    _fix445_new='<span>نوع ماشین‌آلات: ${esc(machineLabel)}</span><span>نوع توافق: ${esc(unit)}</span></div>'
    if _fix445_old in _fix445_block:
        _fix445_block=_fix445_block.replace(_fix445_old,_fix445_new,1)
    elif _fix445_new not in _fix445_block:
        raise SystemExit(f'FIX445 driver details anchor missing in {_fix445_p}')
    _fix445_old2='<div class="info">نوع توافق: ${esc(unit)}</div><div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'
    _fix445_new2='<div class="info">مبلغ توافقی هر ساعت کارکرد: ${fa(rate)} تومان</div>'
    if _fix445_old2 in _fix445_block:
        _fix445_block=_fix445_block.replace(_fix445_old2,_fix445_new2,1)
    elif _fix445_new2 not in _fix445_block:
        raise SystemExit(f'FIX445 work summary anchor missing in {_fix445_p}')
    _fix445_s=_fix445_s[:_fix445_start]+_fix445_block+_fix445_s[_fix445_end:]
    _fix445_p.write_text(_fix445_s,encoding='utf-8')
if len({_Fix445Hash.sha256(p.read_bytes()).hexdigest() for p in _fix445_files})!=1:
    raise SystemExit('FIX445 runtime mirrors differ')
print('FIX445 moved agreement type into driver details and preserved exact work summary order.')
