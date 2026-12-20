from pathlib import Path
import hashlib

R=Path("."); A=R/"app/src/main/assets/www"; P=A/"patches.js"
if not P.is_file(): raise SystemExit("FIX521: patches.js missing")
p=P.read_text(encoding="utf-8")
old="  select.innerHTML=options.join('');"
new="""  const html=options.join('');
  // Avoid rewriting an unchanged select: FIX520's subtree observer watches this node.
  if(select.dataset.fix520Options===html)return;
  select.dataset.fix520Options=html;
  select.innerHTML=html;"""
if old not in p: raise SystemExit("FIX521: expected FIX520 selector writer not found")
if "FIX521: prevent periodic driver selector mutation loop" not in p:
 p=p.replace(old,new,1)
 p=p.replace("/* FIX520: populate periodic driver selector", "/* FIX521: prevent periodic driver selector mutation loop. */\n/* FIX520: populate periodic driver selector",1)
P.write_text(p,encoding="utf-8")
for dest in (R/"patches.js",R/"WEB_VERSION/patches.js"): dest.write_bytes(P.read_bytes())
for n in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 files=[R/n,R/"WEB_VERSION"/n,A/n]
 if any(not x.is_file() for x in files) or len({hashlib.sha256(x.read_bytes()).hexdigest() for x in files})!=1: raise SystemExit("FIX521 runtime mirror mismatch: "+n)
if "select.dataset.fix520Options===html" not in p: raise SystemExit("FIX521 guard audit failed")
print("FIX521 OK: periodic driver selector updates only when option HTML changes; MutationObserver cannot self-trigger an endless DOM rewrite.")
