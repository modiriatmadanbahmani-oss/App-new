from pathlib import Path
import hashlib, re

ROOT=Path('.')
PATCHES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
PERSIST=[ROOT/'persist.js',ROOT/'WEB_VERSION/persist.js',ROOT/'app/src/main/assets/www/persist.js']
SW=[ROOT/'sw.js',ROOT/'WEB_VERSION/sw.js',ROOT/'app/src/main/assets/www/sw.js']

CSS="""/* FIX467: target the actual final loading form and force a single column. */
#loadingForm315{grid-template-columns:minmax(0,1fr)!important;grid-auto-flow:row!important;width:100%!important;max-width:100%!important}
#loadingForm315>div{grid-column:1/-1!important;width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box!important}
#loadingForm315 input[name="plateLeft"],
#loadingForm315 input[name="plateMiddle"],
#loadingForm315 input[name="plateRight"]{font-family:Tahoma,Arial,sans-serif!important;font-size:clamp(17px,5.2vw,30px)!important;font-weight:900!important}
"""
JS="""/* FIX467: convert loading-form plate digits to Persian while the user types. */
(function(){
  const previous=window.loadingPage;
  if(typeof previous!=='function'||previous.__fix467)return;
  const toFa=s=>String(s??'').replace(/[0-9٠-٩]/g,d=>{
    const n=d>='0'&&d<='9'?d.charCodeAt(0)-48:'٠١٢٣٤٥٦٧٨٩'.indexOf(d);
    return '۰۱۲۳۴۵۶۷۸۹'[n];
  });
  const bind=()=>{
    const form=document.getElementById('loadingForm315');
    if(!form||form.dataset.fix467Bound==='1')return;
    form.dataset.fix467Bound='1';
    const names=['plateLeft','plateMiddle','plateRight'];
    const normalize=el=>{
      if(!el)return;
      const before=el.value;
      const max=Number(el.maxLength)>0?Number(el.maxLength):3;
      const after=toFa(before).replace(/[^۰-۹]/g,'').slice(0,max);
      if(before!==after){
        const pos=el.selectionStart;
        el.value=after;
        try{const next=Math.min(after.length,Number.isInteger(pos)?pos:after.length);el.setSelectionRange(next,next)}catch(_){}
      }
    };
    names.forEach(name=>{
      const el=form.elements.namedItem(name);
      if(!el)return;
      normalize(el);
      el.setAttribute('inputmode','numeric');
      el.addEventListener('input',()=>normalize(el));
      el.addEventListener('change',()=>normalize(el));
      el.addEventListener('blur',()=>normalize(el));
      el.addEventListener('paste',()=>setTimeout(()=>normalize(el),0));
    });
    form.addEventListener('submit',()=>{
      names.forEach(name=>normalize(form.elements.namedItem(name)));
    },true);
  };
  const wrapped=function(){
    const result=previous.apply(this,arguments);
    bind();
    setTimeout(bind,0);
    return result;
  };
  wrapped.__fix467=true;
  window.loadingPage=wrapped;
})();
"""
for p in PATCHES:
    if not p.is_file(): raise SystemExit(f'Missing runtime file: {p}')
    s=p.read_text(encoding='utf-8')
    if 'FIX467: convert loading-form plate digits to Persian' not in s:
        s+='\n(function(){if(document.getElementById("fix467LoadingPlateStyle"))return;const st=document.createElement("style");st.id="fix467LoadingPlateStyle";st.textContent='+repr(CSS)+';document.head.appendChild(st)})();\n'+JS+'\n'
    p.write_text(s,encoding='utf-8')
for p in PERSIST:
    if not p.is_file(): raise SystemExit(f'Missing runtime file: {p}')
    s=p.read_text(encoding='utf-8')
    s=re.sub(r"(patches\\.js\\?v=)\\d+",r"\\g<1>467",s)
    p.write_text(s,encoding='utf-8')
for p in SW:
    if not p.is_file(): raise SystemExit(f'Missing runtime file: {p}')
    s=p.read_text(encoding='utf-8')
    s=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix467-persian-plate-input';", s, count=1)
    if "mineapp-fix467-persian-plate-input" not in s: raise SystemExit(f'Could not bump cache in {p}')
    p.write_text(s,encoding='utf-8')
for group,label in [(PATCHES,'patches.js'),(PERSIST,'persist.js'),(SW,'sw.js')]:
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes)!=1: raise SystemExit(f'FIX467 runtime mirrors differ: {label}')
print('FIX467 applied to the actual final form id loadingForm315. Persian digits are normalized on input, paste, blur and submit; cache version bumped.')
