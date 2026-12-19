from pathlib import Path
import hashlib

ROOT = Path(".")
MIRRORS = [
    ROOT / "patches.js",
    ROOT / "WEB_VERSION/patches.js",
    ROOT / "app/src/main/assets/www/patches.js",
]

# FIX483 targeted class names from an older preview. The active FIX372 preview
# actually renders its action row as .f372-actions and its details as .f372-grid.
# GPS is already one of the fields in that grid, so do not append a duplicate.
OLD_GPS = """  // FIX483: ensure coordinates are visible in the on-screen confirmation preview too.
  (function(){
    const details=o.querySelector('.lp-details');
    if(!details||details.querySelector('.fix483-gps-field'))return;
    let lat=String(r['عرض جغرافیایی GPS']||'').trim();
    let lon=String(r['طول جغرافیایی GPS']||'').trim();
    const combined=String(r['GPS محل بارگیری']||'').trim();
    if((!lat||!lon)&&combined){
      const pair=combined.split(/[,،؛\\s]+/).filter(Boolean);
      if(!lat&&pair[0])lat=pair[0];
      if(!lon&&pair[1])lon=pair[1];
    }
    const field=document.createElement('div');field.className='lp-field fix483-gps-field';
    const label=document.createElement('b');label.textContent='مختصات جغرافیایی محل بارگیری (عرض، طول)';
    const value=document.createElement('span');value.textContent=lat&&lon?(lat+' ، '+lon):(combined||'ثبت نشده');
    value.setAttribute('dir','ltr');value.style.cssText='direction:ltr!important;unicode-bidi:isolate!important;text-align:left!important;font-family:Arial,Tahoma,sans-serif!important;overflow-wrap:anywhere';
    field.append(label,value);field.style.cssText='grid-column:1/-1!important;display:flex!important;justify-content:space-between!important;gap:8px!important;align-items:center!important';
    details.appendChild(field);
  })();

"""
NEW_GPS = """  // FIX484: GPS is already rendered by the active FIX372 preview field list.

"""
OLD_TOOLBAR = "    const toolbar=o.querySelector('.lp-toolbar');"
NEW_TOOLBAR = "    const toolbar=o.querySelector('.f372-actions');"
for path in MIRRORS:
    source = path.read_text(encoding="utf-8")
    if "const toolbar=o.querySelector('.lp-toolbar');" in source:
        if source.count(OLD_TOOLBAR) != 1:
            raise SystemExit(f"{path}: unexpected old toolbar selector count")
        source = source.replace(OLD_TOOLBAR, NEW_TOOLBAR, 1)
    elif "const toolbar=o.querySelector('.f372-actions');" not in source:
        raise SystemExit(f"{path}: active preview action row not found")
    if OLD_GPS in source:
        source = source.replace(OLD_GPS, NEW_GPS, 1)
    # Verify the button is inserted into the real action row before final save.
    if "const toolbar=o.querySelector('.f372-actions');" not in source:
        raise SystemExit(f"{path}: FIX484 action-row selector missing")
    # FIX486: wrap all three preview actions on narrow phones; the old nowrap row clipped JPG off-screen.
    source = source.replace("const toolbar=o.querySelector('.f372-actions');", "const toolbar=o.querySelector('.f372-actions');\\n    if(toolbar){toolbar.style.setProperty('display','flex','important');toolbar.style.setProperty('flex-wrap','wrap','important');toolbar.style.setProperty('justify-content','center','important');toolbar.style.setProperty('width','100%','important');toolbar.style.setProperty('box-sizing','border-box','important');Array.from(toolbar.querySelectorAll('button')).forEach(b=>{b.style.setProperty('flex','1 1 105px','important');b.style.setProperty('min-width','0','important');b.style.setProperty('max-width','100%','important');b.style.setProperty('white-space','normal','important');});}")
    if "flex-wrap" not in source:
        raise SystemExit(f"{path}: FIX486 responsive action row patch failed")
    if "toolbar.insertBefore(jpg,finalButton||null);" not in source:
        raise SystemExit(f"{path}: independent JPG insertion missing")
    path.write_text(source, encoding="utf-8")

hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS}
if len(hashes) != 1:
    raise SystemExit("FIX484: patches.js runtime mirrors diverged")
print("FIX484 applied: independent JPG button now attaches to the actual FIX372 preview action row; existing GPS field is preserved without duplication.")
