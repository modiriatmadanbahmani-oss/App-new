from pathlib import Path
import re, shutil

ROOT=Path(".")
base=ROOT/"app/src/main/assets/www"
required=[ROOT/"app.js",ROOT/"WEB_VERSION/app.js",base/"app.js",
          ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",base/"patches.js",
          ROOT/"persist.js",ROOT/"WEB_VERSION/persist.js",base/"persist.js",
          ROOT/"sw.js",ROOT/"WEB_VERSION/sw.js",base/"sw.js"]
missing=[str(p) for p in required if not p.is_file()]
if missing: raise SystemExit("Missing runtime mirrors: "+", ".join(missing))

marker="/* FIX461: restore native biometric enablement and admin biometric login */"
patch=r'''
/* FIX461: restore native biometric enablement and admin biometric login */
(function(){
  if(window.__FIX461_BIOMETRIC_READY__) return;
  window.__FIX461_BIOMETRIC_READY__=true;
  let pending=null;
  const toast=(m)=>{if(typeof window.appToast==="function")window.appToast(m);else alert(m)};
  const bridge=()=>window.MineAuth&&typeof window.MineAuth.isAvailable==="function"&&window.MineAuth.isAvailable();
  window.fix2511SetBiometricEnabled=function(enabled,who){
    if(!enabled){localStorage.removeItem("mineBiometric:admin");toast("ورود اثر انگشت غیرفعال شد");if(typeof window.settingsPage==="function")window.settingsPage();return;}
    if(who!=="مدیریت"){toast("فعال‌سازی اثر انگشت فقط توسط مدیریت مجاز است");return;}
    if(!bridge()){toast("این قابلیت فقط در نسخه اندروید و با اثر انگشت ثبت‌شده گوشی فعال می‌شود");return;}
    pending={mode:"enable"};
    window.MineAuth.authenticate("فعال‌سازی ورود اثر انگشت مدیریت");
  };
  window.onMineBiometricResult=function(ok){
    const task=pending;pending=null;
    if(!task)return;
    if(!ok){toast("احراز هویت انجام نشد یا لغو شد");return;}
    if(task.mode==="enable"){
      localStorage.setItem("mineBiometric:admin","1");
      toast("ورود اثر انگشت مدیریت فعال شد");
      if(typeof window.settingsPage==="function")window.settingsPage();
    }else if(task.mode==="login"){
      if(localStorage.getItem("mineBiometric:admin")!=="1"){toast("ورود اثر انگشت فعال نیست");return;}
      if(typeof window.loginAs==="function")window.loginAs("مدیریت");
    }
  };
  const oldShow=window.showLoginForm;
  if(typeof oldShow==="function"){
    window.showLoginForm=function(kind){
      oldShow.apply(this,arguments);
      if(kind!=="مدیریت"||localStorage.getItem("mineBiometric:admin")!=="1")return;
      const host=document.getElementById("authForm");
      if(!host||host.querySelector("#fix461BioLogin"))return;
      const b=document.createElement("button");b.type="button";b.id="fix461BioLogin";b.className="save";
      b.textContent="ورود مدیریت با اثر انگشت";
      b.onclick=function(){
        if(!bridge()){toast("حسگر اثر انگشت در دسترس نیست");return;}
        pending={mode:"login"};window.MineAuth.authenticate("ورود مدیریت");
      };
      host.appendChild(b);
    };
  }
})();
'''
p=base/"patches.js"
s=p.read_text(encoding="utf-8")
if marker not in s:
    s += "\n"+marker+"\n"+patch
p.write_text(s,encoding="utf-8")
# Cache-bust every runtime mirror so the WebView and service worker cannot retain old JS.
for name in ["app.js","patches.js","persist.js","index.html","style.css","sw.js"]:
    src=base/name
    if not src.exists():
        if name=="style.css" and (base/"styles.css").exists(): continue
        raise SystemExit(f"Required runtime file missing: {src}")
    content=src.read_text(encoding="utf-8")
    if name=="persist.js":
        content=re.sub(r"app\.js\?v=\d+", "app.js?v=461", content)
        content=re.sub(r"patches\.js\?v=\d+", "patches.js?v=461", content)
        content=re.sub(r"fix429-route\.js\?v=\d+", "fix429-route.js?v=461", content)
    elif name=="sw.js":
        content=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix461-biometric-storage';", content)
    elif name=="index.html":
        content=re.sub(r"(style\.css\?v=)\d+", r"\g<1>461", content)
    src.write_text(content,encoding="utf-8")
    for mirror in [ROOT/name, ROOT/"WEB_VERSION"/name]:
        mirror.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,mirror)
# Reassert identical runtime files and verify required loading submenu survives.
for name in ["app.js","patches.js","persist.js","index.html","sw.js"]:
    files=[ROOT/name,ROOT/"WEB_VERSION"/name,base/name]
    hashes={__import__("hashlib").sha256(x.read_bytes()).hexdigest() for x in files}
    if len(hashes)!=1: raise SystemExit(f"Runtime mirror mismatch: {name}")
js=(base/"patches.js").read_text(encoding="utf-8")
for text in ["ثبت بارگیری","گزارشات بارگیری","راننده‌های بارگیری","FIX461","onMineBiometricResult"]:
    if text not in js: raise SystemExit(f"Required feature missing: {text}")
# Restore the historic Android package ID so updates target the original app sandbox.
gradle=ROOT/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"applicationId\s+['\"][^'\"]+['\"]", "applicationId 'modiriat.madan'", g, count=1)
g=re.sub(r"versionCode\s+\d+", "versionCode 500", g, count=1)
g=re.sub(r'versionName\s+"[^"]+"', 'versionName "25.307"', g, count=1)
gradle.write_text(g,encoding="utf-8")
if "applicationId 'modiriat.madan'" not in g: raise SystemExit("Historic package ID was not restored")
print("FIX461 applied: biometric bridge, admin login, original package ID, cache bust, menu checks, mirrors.")
