from pathlib import Path
import hashlib, re

ROOT=Path('.')
APP_FILES=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
PATCH_FILES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
PERSIST_FILES=[ROOT/'persist.js',ROOT/'WEB_VERSION/persist.js',ROOT/'app/src/main/assets/www/persist.js']
SW_FILES=[ROOT/'sw.js',ROOT/'WEB_VERSION/sw.js',ROOT/'app/src/main/assets/www/sw.js']

plate_old="const plateLetterRaw=String(record?.plateLetter||rawPlate[1]||'').trim();const validPlateLetter=(plateLetterRaw==='الف'||/^[\\u0621-\\u064A\\u066E-\\u06D3]$/.test(plateLetterRaw))?plateLetterRaw:'';const plate=[record?.plateLeft||rawPlate[0]||'',validPlateLetter,record?.plateMiddle||rawPlate[2]||'',record?.plateRight||rawPlate[3]||''];"
plate_new="""const validPlateChar=/^[\\u0621-\\u064A\\u066E-\\u06D3]$/;
    const plateLetterCandidates=[record?.plateLetter,...rawPlate].map(v=>String(v||'').trim()).filter(Boolean);
    const validPlateLetter=plateLetterCandidates.find(v=>validPlateChar.test(v))||'';
    const plate=[record?.plateLeft||rawPlate[0]||'',validPlateLetter,record?.plateMiddle||rawPlate[2]||'',record?.plateRight||rawPlate[3]||''];"""
css_anchor='</style><div class="lp-question">'
css=r"""
      /* FIX473: compact, balanced one-page A4 loading preview with visible signature fields. */
      #loadingA4Confirm .lp-wrap{width:min(100%,794px)!important;margin:8px auto!important;padding:5px!important}
      #loadingA4Confirm .lp-sheet{min-height:0!important;height:auto!important;padding:9px!important;box-sizing:border-box!important}
      #loadingA4Confirm .lp-head{padding:7px!important;margin-bottom:7px!important}
      #loadingA4Confirm .lp-head h2{font-size:18px!important;margin:0 0 3px!important}
      #loadingA4Confirm .lp-head p{font-size:11px!important}
      #loadingA4Confirm .lp-section-title{font-size:13px!important;margin:5px 0!important}
      #loadingA4Confirm .lp-details{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:4px!important}
      #loadingA4Confirm .lp-field{padding:5px 6px!important;gap:4px!important;font-size:10px!important;line-height:1.35!important;min-height:0!important}
      #loadingA4Confirm .lp-field b{font-size:10px!important}
      #loadingA4Confirm .lp-field span{font-size:10px!important;overflow-wrap:anywhere!important}
      #loadingA4Confirm .lp-weights{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:5px!important;margin-top:6px!important}
      #loadingA4Confirm .lp-weight{padding:5px 3px!important;font-size:11px!important;line-height:1.4!important}
      #loadingA4Confirm .lp-weight b{font-size:11px!important}
      #loadingA4Confirm .lp-plate{width:min(68%,360px)!important;aspect-ratio:750/221!important;margin:5px auto!important}
      #loadingA4Confirm .lp-plate img{object-fit:contain!important}
      #loadingA4Confirm .lp-plate span{top:20%!important;height:60%!important;font-weight:900!important;color:#050505!important;text-shadow:0 0 1px #fff!important}
      #loadingA4Confirm .lp-p1{left:16.5%!important;width:15%!important;font-size:clamp(19px,4vw,36px)!important}
      #loadingA4Confirm .lp-p2{left:32%!important;width:18%!important;font-size:clamp(22px,4.4vw,38px)!important;background:transparent!important;z-index:3!important;overflow:visible!important}
      #loadingA4Confirm .lp-p3{left:53%!important;width:21%!important;font-size:clamp(19px,4vw,36px)!important}
      #loadingA4Confirm .lp-p4{left:79%!important;width:12%!important;font-size:clamp(13px,2.7vw,23px)!important}
      #loadingA4Confirm .lp-photos{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:6px!important;margin-top:5px!important}
      #loadingA4Confirm .lp-photo{padding:4px!important;font-size:11px!important;min-height:0!important}
      #loadingA4Confirm .lp-photo img{width:100%!important;height:74px!important;object-fit:contain!important;background:#fff!important}
      #loadingA4Confirm .lp-empty{height:74px!important}
      #loadingA4Confirm .lp-signs{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:6px!important;margin-top:6px!important}
      #loadingA4Confirm .lp-sign{min-height:38px!important;padding:5px!important;font-size:10px!important}
      #loadingA4Confirm .lp-sign img{max-height:28px!important}
      #loadingA4Confirm .lp-line{height:20px!important}
      @media(max-width:600px){
        #loadingA4Confirm .lp-wrap{padding:3px!important;margin:0 auto!important}
        #loadingA4Confirm .lp-sheet{padding:6px!important}
        #loadingA4Confirm .lp-field{font-size:9px!important;padding:4px!important}
        #loadingA4Confirm .lp-field b,#loadingA4Confirm .lp-field span{font-size:9px!important}
        #loadingA4Confirm .lp-plate{width:min(68%,300px)!important}
        #loadingA4Confirm .lp-photo img,#loadingA4Confirm .lp-empty{height:68px!important}
      }
      @page{size:A4 portrait;margin:6mm}
      @media print{
        html,body{width:210mm!important;height:297mm!important;margin:0!important;padding:0!important;background:#fff!important}
        #loadingA4Confirm{position:static!important;inset:auto!important;display:block!important;overflow:visible!important;background:#fff!important}
        #loadingA4Confirm .lp-question,#loadingA4Confirm .lp-toolbar{display:none!important}
        #loadingA4Confirm .lp-wrap{width:198mm!important;max-width:198mm!important;margin:0 auto!important;padding:0!important}
        #loadingA4Confirm .lp-sheet{width:198mm!important;height:285mm!important;min-height:0!important;max-height:285mm!important;overflow:hidden!important;padding:5mm!important;border:0!important;box-shadow:none!important}
        #loadingA4Confirm .lp-head{padding:5mm!important;margin-bottom:3mm!important}
        #loadingA4Confirm .lp-head h2{font-size:15pt!important}
        #loadingA4Confirm .lp-head p{font-size:9pt!important}
        #loadingA4Confirm .lp-section-title{font-size:9pt!important;margin:2mm 0!important}
        #loadingA4Confirm .lp-details{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:1.5mm!important}
        #loadingA4Confirm .lp-field{padding:1.5mm 2mm!important;font-size:7.5pt!important;line-height:1.2!important}
        #loadingA4Confirm .lp-field b,#loadingA4Confirm .lp-field span{font-size:7.5pt!important}
        #loadingA4Confirm .lp-weights{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:2mm!important;margin-top:2mm!important}
        #loadingA4Confirm .lp-weight{padding:2mm!important;font-size:8pt!important}
        #loadingA4Confirm .lp-plate{width:62mm!important;margin:2mm auto!important}
        #loadingA4Confirm .lp-p1,#loadingA4Confirm .lp-p3{font-size:18pt!important}
        #loadingA4Confirm .lp-p2{font-size:20pt!important}
        #loadingA4Confirm .lp-p4{font-size:12pt!important}
        #loadingA4Confirm .lp-photos{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:2mm!important;margin-top:2mm!important}
        #loadingA4Confirm .lp-photo{padding:1mm!important;font-size:8pt!important}
        #loadingA4Confirm .lp-photo img{height:25mm!important;object-fit:contain!important}
        #loadingA4Confirm .lp-empty{height:25mm!important}
        #loadingA4Confirm .lp-signs{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:2mm!important;margin-top:2mm!important}
        #loadingA4Confirm .lp-sign{min-height:14mm!important;padding:1.5mm!important;font-size:8pt!important}
        #loadingA4Confirm .lp-sign img{max-height:9mm!important}
        #loadingA4Confirm .lp-line{height:7mm!important}
      }
"""
for p in APP_FILES:
    s=p.read_text(encoding='utf-8')
    if s.count(plate_old)!=1:
        raise SystemExit(f'FIX473 plate anchor count in {p}: {s.count(plate_old)}')
    s=s.replace(plate_old,plate_new,1)
    if s.count(css_anchor)!=1:
        raise SystemExit(f'FIX473 preview CSS anchor count in {p}: {s.count(css_anchor)}')
    s=s.replace(css_anchor,css+'\n      '+css_anchor,1)
    p.write_text(s,encoding='utf-8')

start="  function bind(){\n    const form=document.getElementById('loadingForm315')||document.getElementById('loadingForm');"
end="  // Capture every successful loading-record write and maintain the shared driver directory."
for p in PATCH_FILES:
    s=p.read_text(encoding='utf-8')
    a=s.find(start)
    b=s.find(end,a+len(start)) if a>=0 else -1
    if a<0 or b<0:
        raise SystemExit(f'FIX473 driver picker block not found in {p}')
    s=s[:a]+"  // FIX473: remove the extra registered-driver picker from the loading form; keep profile syncing.\n  function bind(){return;}\n"+s[b:]
    p.write_text(s,encoding='utf-8')

for p in PERSIST_FILES:
    s=p.read_text(encoding='utf-8')
    s=s.replace('app.js?v=472','app.js?v=473').replace('patches.js?v=472','patches.js?v=473')
    p.write_text(s,encoding='utf-8')
for p in SW_FILES:
    s=p.read_text(encoding='utf-8')
    s=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-fix473-a4-plate-signatures';",s,count=1)
    p.write_text(s,encoding='utf-8')

for group,label in [(APP_FILES,'app.js'),(PATCH_FILES,'patches.js'),(PERSIST_FILES,'persist.js'),(SW_FILES,'sw.js')]:
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes)!=1: raise SystemExit(f'FIX473 runtime mirrors mismatch: {label}')
print('FIX473 applied: balanced A4 one-page preview, larger readable plate digits and extracted plate letter, visible signature area, removed driver-picker box only.')
