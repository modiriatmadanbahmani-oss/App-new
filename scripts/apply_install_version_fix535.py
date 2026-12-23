from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing after source extraction")

source = path.read_text(encoding="utf-8")
# FIX535 used versionCode 2000000239. FIX539 accidentally returned to a
# lower base (1926639658), which can be rejected as a downgrade by Android.
# Keep every later build above FIX535 while retaining the workflow run number.
source, count = re.subn(
    r"versionCode\s+[^\n]+",
    "versionCode = 2000000239 + releaseRunNumber",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set monotonic versionCode")

source, count = re.subn(
    r'versionName\s+"[^"]+"',
    'versionName "26.2232"',
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set versionName")

path.write_text(source, encoding="utf-8")
print("FIX540: versionCode = 2000000239 + releaseRunNumber; versionName 26.2232")
