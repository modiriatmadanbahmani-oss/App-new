from pathlib import Path
import re, hashlib

ROOT = Path(".")
base = ROOT / "app/src/main/assets/www"
styles = [ROOT / "style.css", ROOT / "WEB_VERSION/style.css", base / "style.css"]
index_files = [ROOT / "index.html", ROOT / "WEB_VERSION/index.html", base / "index.html"]
persist_files = [ROOT / "persist.js", ROOT / "WEB_VERSION/persist.js", base / "persist.js"]
sw_files = [ROOT / "sw.js", ROOT / "WEB_VERSION/sw.js", base / "sw.js"]

for p in styles + index_files + persist_files + sw_files:
    if not p.is_file():
        raise SystemExit(f"FIX462 required runtime mirror missing: {p}")

marker = "/* FIX462: render every rental-contract form field on its own full-width line */"
css = """
/* FIX462: render every rental-contract form field on its own full-width line */
#fix403Form .fix403-grid {
  display: grid !important;
  grid-template-columns: minmax(0, 1fr) !important;
  grid-auto-flow: row !important;
  gap: 12px !important;
}
#fix403Form .fix403-field,
#fix403Form .fix403-field.fix403-full {
  grid-column: 1 / -1 !important;
  display: flex;
  flex-direction: column;
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
}
#fix403Form .fix403-field > label,
#fix403Form .fix403-field > input,
#fix403Form .fix403-field > select,
#fix403Form .fix403-field > textarea,
#fix403Form .fix403-field > .fix403-money-input-wrap,
#fix403Form .fix403-field > small {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}
#fix403Form .fix403-section {
  display: block;
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}
#fix403Form .fix403-money-input-wrap {
  display: flex;
  align-items: stretch;
  width: 100%;
}
#fix403Form .fix403-money-input-wrap input {
  flex: 1 1 auto;
  min-width: 0;
}
#fix403Form .fix403-money-suffix {
  flex: 0 0 auto;
}
"""
for p in styles:
    s = p.read_text(encoding="utf-8")
    if marker not in s:
        s += "\n" + css
    p.write_text(s, encoding="utf-8")

# Force a fresh stylesheet, scripts and service-worker cache in Android WebView.
for p in index_files:
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(style\\.css\\?v=)\\d+", r"\\g<1>462", s)
    p.write_text(s, encoding="utf-8")
for p in persist_files:
    s = p.read_text(encoding="utf-8")
    for name in ("app.js", "patches.js", "fix429-route.js"):
        s = re.sub(r"(" + re.escape(name) + r r"\\?v=)\\d+", r"\\g<1>462", s)
    p.write_text(s, encoding="utf-8")
for p in sw_files:
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix462-rental-form-one-column';", s, count=1)
    if "mineapp-fix462-rental-form-one-column" not in s:
        raise SystemExit(f"FIX462 service-worker cache update failed: {p}")
    p.write_text(s, encoding="utf-8")

# All three runtime copies must be byte-identical.
for group, label in [(styles, "style.css"), (index_files, "index.html"), (persist_files, "persist.js"), (sw_files, "sw.js")]:
    hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes) != 1:
        raise SystemExit(f"FIX462 runtime mirrors differ: {label}")

final_css = base.joinpath("style.css").read_text(encoding="utf-8")
if marker not in final_css or "grid-template-columns: minmax(0, 1fr) !important" not in final_css:
    raise SystemExit("FIX462 one-column form CSS validation failed")
print("FIX462 applied: rental excavator contract fields are full-width, one per line on every screen size; WebView caches bumped.")
