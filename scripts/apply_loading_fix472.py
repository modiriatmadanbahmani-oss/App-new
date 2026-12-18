from pathlib import Path
import hashlib

ROOT=Path('.')
APPS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
PATCHES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
PERSIST=[ROOT/'persist.js',ROOT/'WEB_VERSION/persist.js',ROOT/'app/src/main/assets/www/persist.js']
SW=[ROOT/'sw.js',ROOT/'WEB_VERSION/sw.js',ROOT/'app/src/main/assets/www/sw.js']

def once(s, old, new, label, p):
    n=s.count(old)
    if n!=1:
        raise SystemExit(f'FIX472 {label}: expected exactly one anchor in {p}, found {n}')
    return s.replace(old,new,1)

for p in APPS:
    s=p.read_text(encoding='utf-8')
    s=once(s,
      "@media(max-width:600px){#loadingA4Confirm .lp-wrap{padding:6px;margin:0}#loadingA4Confirm .lp-sheet{padding:9px;min-height:0}#loadingA4Confirm .lp-head h2{font-size:18px}#loadingA4Confirm .lp-details{grid-template-columns:1fr 1fr}#loadingA4Confirm .lp-field{font-size:11px;padding:7px;display:block}#loadingA4Confirm .lp-field b,#loadingA4Confirm .lp-field span{display:block}#loadingA4Confirm .lp-weights{grid-template-columns:1fr}#loadingA4Confirm .lp-plate{width:96%}#loadingA4Confirm .lp-photos{grid-template-columns:1fr 1fr}#loadingA4Confirm .lp-photo img,#loadingA4Confirm .lp-empty{height:105px}#loadingA4Confirm .lp-signs{grid-template-columns:1fr}}",
      "@media(max-width:600px){#loadingA4Confirm .lp-wrap{padding:4px;margin:0}#loadingA4Confirm .lp-sheet{padding:8px;min-height:0}#loadingA4Confirm .lp-head h2{font-size:18px}#loadingA4Confirm .lp-details{grid-template-columns:1fr 1fr}#loadingA4Confirm .lp-field{font-size:11px;padding:7px;display:block}#loadingA4Confirm .lp-field b,#loadingA4Confirm .lp-field span{display:block}#loadingA4Confirm .lp-weights{grid-template-columns:repeat(3,minmax(0,1fr))}#loadingA4Confirm .lp-weight{padding:7px 3px;font-size:11px;overflow-wrap:anywhere}#loadingA4Confirm .lp-plate{width:min(82%,430px)}#loadingA4Confirm .lp-photos{grid-template-columns:1fr 1fr}#loadingA4Confirm .lp-photo{padding:5px}#loadingA4Confirm .lp-photo img,#loadingA4Confirm .lp-empty{height:120px}#loadingA4Confirm .lp-signs{grid-template-columns:1fr 1fr}}",
      'mobile preview layout',p)
    s=once(s,
      "const image=v=>v&&typeof v==='object'&&v.data?v.data:(typeof v==='string'&&v.startsWith('data:image/')?v:'');",
      "const image=v=>{if(typeof v==='string')return v.startsWith('data:image/')?v:'';if(v&&typeof v==='object'){const d=v.data||v.base64||v.uri||v.url;if(typeof d==='string')return d.startsWith('data:image/')?d:(d.startsWith('http')?d:'');}return '';};",
      'preview image source compatibility',p)
    s=once(s,
      "const plate=[record?.plateLeft||rawPlate[0]||'',record?.plateLetter||rawPlate[1]||'',record?.plateMiddle||rawPlate[2]||'',record?.plateRight||rawPlate[3]||''];",
      "const plateLetterRaw=String(record?.plateLetter||rawPlate[1]||'').trim();const validPlateLetter=(plateLetterRaw==='الف'||/^[\\u0621-\\u064A\\u066E-\\u06D3]$/.test(plateLetterRaw))?plateLetterRaw:'';const plate=[record?.plateLeft||rawPlate[0]||'',validPlateLetter,record?.plateMiddle||rawPlate[2]||'',record?.plateRight||rawPlate[3]||''];",
      'plate field validation',p)
    s=once(s,
      "#loadingA4Confirm .lp-line{height:42px;border-bottom:1px dotted #777}",
      """#loadingA4Confirm .lp-line{height:42px;border-bottom:1px dotted #777}
      /* FIX472: keep the confirmation sheet balanced on phones and true A4 when printed. */
      #loadingA4Confirm .lp-wrap{width:min(100%,794px);padding:8px;margin:8px auto}
      #loadingA4Confirm .lp-sheet{width:100%;min-height:0;padding:14px;box-sizing:border-box}
      #loadingA4Confirm .lp-weights{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:7px!important}
      #loadingA4Confirm .lp-weight{min-width:0;padding:8px 4px;line-height:1.55;overflow-wrap:anywhere}
      #loadingA4Confirm .lp-plate{width:min(82%,430px);aspect-ratio:750/221;margin:10px auto}
      #loadingA4Confirm .lp-plate img{object-fit:contain!important}
      #loadingA4Confirm .lp-plate span{font-family:Tahoma,Arial,sans-serif}
      #loadingA4Confirm .lp-photos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
      #loadingA4Confirm .lp-photo{min-width:0;min-height:130px}
      #loadingA4Confirm .lp-photo img{width:100%;height:145px;object-fit:contain;background:#fff;image-rendering:auto}
      #loadingA4Confirm .lp-empty{height:145px}
      #loadingA4Confirm .lp-signs{grid-template-columns:repeat(2,minmax(0,1fr))}
      #loadingA4Confirm .lp-field span{direction:auto;unicode-bidi:plaintext}
      @page{size:A4 portrait;margin:8mm}
      @media print{
        html,body{background:#fff!important;margin:0!important;padding:0!important}
        #loadingA4Confirm{position:static!important;inset:auto!important;display:block!important;overflow:visible!important;background:#fff!important}
        #loadingA4Confirm .lp-question,#loadingA4Confirm .lp-toolbar{display:none!important}
        #loadingA4Confirm .lp-wrap{width:190mm!important;max-width:190mm!important;margin:0 auto!important;padding:0!important}
        #loadingA4Confirm .lp-sheet{width:190mm!important;min-height:277mm!important;margin:0!important;padding:7mm!important;border:0!important;box-shadow:none!important}
        #loadingA4Confirm .lp-weights{grid-template-columns:repeat(3,minmax(0,1fr))!important}
        #loadingA4Confirm .lp-photos{grid-template-columns:repeat(2,minmax(0,1fr))!important}
        #loadingA4Confirm .lp-photo img{height:34mm!important;object-fit:contain!important}
        #loadingA4Confirm .lp-empty{height:34mm!important}
        #loadingA4Confirm .lp-plate{width:78mm!important}
        #loadingA4Confirm .lp-signs{grid-template-columns:repeat(2,minmax(0,1fr))!important}
        #loadingA4Confirm .lp-sheet>*{break-inside:avoid}
      }""",
      'A4 and photo preview stylesheet',p)
    p.write_text(s,encoding='utf-8')

# Higher-quality stored images than the old 1400px / 0.72 compression.
for p in PATCHES:
    t=p.read_text(encoding='utf-8')
    if 'FIX471: target the actual loadingForm315' not in t:
        raise SystemExit(f'FIX472 cannot find FIX471 reader in {p}')
    t=once(t,'Math.min(1,1400/im.naturalWidth,1400/im.naturalHeight)','Math.min(1,1800/im.naturalWidth,1800/im.naturalHeight)','photo resolution',p)
    t=once(t,'c.toDataURL(\'image/jpeg\',0.72)','c.toDataURL(\'image/jpeg\',0.86)','photo quality',p)
    p.write_text(t,encoding='utf-8')

for p in PERSIST:
    t=p.read_text(encoding='utf-8')
    t=t.replace('app.js?v=471','app.js?v=472').replace('patches.js?v=471','patches.js?v=472')
    p.write_text(t,encoding='utf-8')
for p in SW:
    t=p.read_text(encoding='utf-8')
    import re
    t=re.sub(r"const CACHE='[^']+';","const CACHE='mineapp-fix472-loading-a4-plate-photos';",t,count=1)
    p.write_text(t,encoding='utf-8')

for group,label in [(APPS,'app.js'),(PATCHES,'patches.js'),(PERSIST,'persist.js'),(SW,'sw.js')]:
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes)!=1:
        raise SystemExit(f'FIX472 runtime mirrors differ: {label}')
print('FIX472 applied: horizontal weights, validated plate letter, A4 print CSS, robust image values, higher photo quality, cache refresh.')
