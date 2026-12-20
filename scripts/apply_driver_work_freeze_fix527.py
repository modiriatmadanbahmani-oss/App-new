from pathlib import Path
import hashlib, re

ROOT=Path(".")
TARGETS=[ROOT/"app/src/main/assets/www/patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX527: patches.js runtime mirror missing")

old517="new MutationObserver(()=>apply(root)).observe(root,{childList:true,subtree:true,characterData:true});"
new517="new MutationObserver(records=>{if(!records.some(x=>x.target===root))return;apply(root)}).observe(root,{childList:true,subtree:false});"
old518="new MutationObserver(()=>setTimeout(persianizePage,0)).observe(observerRoot,{childList:true,subtree:true,characterData:true});"
new518="new MutationObserver(records=>{if(!records.some(x=>x.target===observerRoot))return;persianizePage()}).observe(observerRoot,{childList:true,subtree:false});"

for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    if old517 in s: s=s.replace(old517,new517,1)
    elif new517 not in s: raise SystemExit("FIX527: FIX517 observer anchor missing in "+str(p))
    if old518 in s: s=s.replace(old518,new518,1)
    elif new518 not in s: raise SystemExit("FIX527: FIX518 observer anchor missing in "+str(p))

    start="  window.driverWorkRecordsPage = function(){"
    end="\n  };\n\n  window.driverWorkReportsMenuPage"
    a=s.find(start)
    if a<0: raise SystemExit("FIX527: FIX384 driver records page anchor missing in "+str(p))
    b=s.find(end,a)
    if b<0: raise SystemExit("FIX527: FIX384 driver records page end missing in "+str(p))
    replacement="""  window.driverWorkRecordsPage = function(){
    // FIX527: one pass over history; avoid N repeated full-array filters while rendering folders.
    const records = (typeof load==='function' ? (load('records:کارکرد راننده‌ها')||[]) : []);
    const counts = new Map();
    for (const r of records) {
      const name=String(r?.['نام راننده']||r?.['نام و نام خانوادگی راننده']||'').replace(/\\s+/g,' ').trim();
      if(name) counts.set(name,(counts.get(name)||0)+1);
    }
    const names=[...counts.keys()].sort((a,b)=>a.localeCompare(b,'fa'));
    view.innerHTML = `<div class="page">
      <button class="back" type="button" onclick="driverWorkMenuPage()">بازگشت به منوی کارکرد راننده‌ها</button>
      <h2>فهرست و سوابق راننده‌ها</h2>
      <p>تعداد رانندگان دارای سابقه: ${names.length.toLocaleString('fa-IR')}</p>
      <input id="fix527DriverFolderSearch" type="search" placeholder="جستجوی نام راننده" autocomplete="off">
      <div id="fix384DriverFolders" class="list"></div>
      <button id="fix527MoreDrivers" type="button" style="display:none">نمایش ۱۰۰ راننده بعدی</button>
    </div>`;
    const host=document.getElementById('fix384DriverFolders');
    const search=document.getElementById('fix527DriverFolderSearch');
    const more=document.getElementById('fix527MoreDrivers');
    let shown=100, filtered=names;
    const render=()=>{
      const visible=filtered.slice(0,shown);
      host.innerHTML=visible.map(name=>`<button class="record" type="button" data-driver="${encodeURIComponent(name)}">
        <strong>${esc384(name)}</strong><span>${(counts.get(name)||0).toLocaleString('fa-IR')} سابقه</span>
      </button>`).join('') || '<p>هنوز سابقه‌ای ثبت نشده است.</p>';
      more.style.display=shown<filtered.length?'block':'none';
      more.textContent='نمایش ۱۰۰ راننده بعدی ('+(filtered.length-shown).toLocaleString('fa-IR')+' باقی‌مانده)';
    };
    host.onclick=e=>{
      const b=e.target?.closest?.('button[data-driver]');if(!b)return;
      window.openDriverWorkFolder(decodeURIComponent(b.dataset.driver||''));
    };
    search.oninput=()=>{
      const q=String(search.value||'').trim().toLocaleLowerCase('fa');
      filtered=q?names.filter(n=>n.toLocaleLowerCase('fa').includes(q)):names;
      shown=100;render();
    };
    more.onclick=()=>{shown+=100;render()};
    render();
  };"""
    s=s[:a]+replacement+s[b+len("\n  };"):]
    p.write_text(s,encoding="utf-8")

for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not x.is_file() for x in copies): raise SystemExit("FIX527 missing runtime mirror: "+name)
    if len({hashlib.sha256(x.read_bytes()).hexdigest() for x in copies})!=1: raise SystemExit("FIX527 runtime mirror mismatch: "+name)
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    if old517 in s or old518 in s or "FIX527: one pass over history" not in s:
        raise SystemExit("FIX527 audit failed: "+str(p))
print("FIX527 OK: driver history grouped in one pass, search + 100-item paging; FIX517/FIX518 observers no longer rescan and rewrite the entire view on every nested text mutation; runtime mirrors identical.")
