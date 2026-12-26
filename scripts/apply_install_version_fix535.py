from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing after source extraction")

source = path.read_text(encoding="utf-8")

# FIX546: place every new release above all earlier FIX535/FIX540 builds.
# GITHUB_RUN_NUMBER is monotonically increasing in this APK release workflow.
anchor = "def releaseRunNumber = (System.getenv('GITHUB_RUN_NUMBER') ?: '1').toInteger()"
if anchor not in source:
    raise SystemExit("releaseRunNumber declaration not found")
source, count = re.subn(
    r"versionCode\s*=?\s*[^\n]+",
    "versionCode = (2090000000L + releaseRunNumber).intValue()",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set FIX546 versionCode")

source, count = re.subn(
    r'versionName\s+"[^"]+"',
    'versionName "26.2232"',
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set versionName")

path.write_text(source, encoding="utf-8")
print("FIX546: versionCode 2090000000 + releaseRunNumber; versionName 26.2232")
