from pathlib import Path
import hashlib

files = [
    Path("app.js"),
    Path("WEB_VERSION/app.js"),
    Path("app/src/main/assets/www/app.js"),
]
for path in files:
    if not path.is_file():
        raise SystemExit(f"FIX504 missing runtime file: {path}")
    source = path.read_text(encoding="utf-8")
    start = source.find("function fillDriverWorkDetails(")
    end = source.find("function setupDailyDriverSignature", start)
    if start < 0 or end < 0:
        raise SystemExit(f"FIX504 driver work form function not found: {path}")
    block = source[start:end]

    # Contract remains the default: only the driver-paid meal is checked initially.
    # Unlike FIX449, both controls must remain enabled for day-specific exceptions.
    block = block.replace(
        '<input id="applyBreakfastDeduction" type="checkbox" disabled>',
        '<input id="applyBreakfastDeduction" type="checkbox">'
    )
    block = block.replace(
        '<input id="applyLunchDeduction" type="checkbox" disabled>',
        '<input id="applyLunchDeduction" type="checkbox">'
    )
    if 'id="applyBreakfastDeduction" type="checkbox" disabled' in block or 'id="applyLunchDeduction" type="checkbox" disabled' in block:
        raise SystemExit(f"FIX504 checkbox still disabled in {path}")

    old = """  if(breakfastValue)breakfastValue.value=deductBreakfast?'بله':'خیر';if(lunchValue)lunchValue.value=deductLunch?'بله':'خیر';
  setupDailyDriverSignature();"""
    new = """  if(breakfastValue)breakfastValue.value=deductBreakfast?'بله':'خیر';if(lunchValue)lunchValue.value=deductLunch?'بله':'خیر';
  if(breakfastToggle&&!breakfastToggle.dataset.fix504){breakfastToggle.dataset.fix504='1';breakfastToggle.addEventListener('change',()=>{if(breakfastValue)breakfastValue.value=breakfastToggle.checked?'بله':'خیر';calcWorkTime();});}
  if(lunchToggle&&!lunchToggle.dataset.fix504){lunchToggle.dataset.fix504='1';lunchToggle.addEventListener('change',()=>{if(lunchValue)lunchValue.value=lunchToggle.checked?'بله':'خیر';calcWorkTime();});}
  setupDailyDriverSignature();"""
    if old in block:
        block = block.replace(old, new, 1)
    elif "breakfastToggle.dataset.fix504" not in block or "lunchToggle.dataset.fix504" not in block:
        raise SystemExit(f"FIX504 toggle synchronization anchor missing in {path}")

    source = source[:start] + block + source[end:]
    path.write_text(source, encoding="utf-8")

hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
if len(set(hashes)) != 1:
    raise SystemExit("FIX504 root/web/Android app.js copies differ")
print("FIX504 OK: breakfast and lunch deductions default from the matched contract, remain user-toggleable, and update net minutes/pay immediately.")
