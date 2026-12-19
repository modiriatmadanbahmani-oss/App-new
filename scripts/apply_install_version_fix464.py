from pathlib import Path
import re

p = Path("app/build.gradle")
if not p.is_file():
    raise SystemExit("app/build.gradle not found after source extraction")
s = p.read_text(encoding="utf-8")

# FIX489: Android must see every release as newer than installed 26.306.
s2, count = re.subn(r"versionCode\s+[^\n]+", "versionCode 2000 + releaseRunNumber", s, count=1)
if count != 1:
    raise SystemExit("Could not safely update versionCode")
s3, count = re.subn(r'versionName\s+"[^"]+"', 'versionName "26.@@VERSION_EXPR@@"', s2, count=1)
if count != 1:
    raise SystemExit("Could not safely update versionName")
s3 = s3.replace("@@VERSION_EXPR@@", "$" + "{2000 + releaseRunNumber}")
p.write_text(s3, encoding="utf-8")

m = re.search(r"versionCode\s+([^\n]+)", s3)
n = re.search(r'versionName\s+"([^"]+)"', s3)
print("FIX489 monotonic install version:", m.group(1), n.group(1))
