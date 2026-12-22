from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing after source extraction")

source = path.read_text(encoding="utf-8")
# The previously installed APK has versionCode 1926639658. FIX491 wrapped
# GitHub run IDs modulo 1e9, which made the next APK lower than that version.
# Reserve a monotonic range above the installed build, using the caller run
# number for subsequent releases while staying below Android's signed-int max.
source, count = re.subn(
    r"versionCode\\s+[^\\n]+",
    "versionCode = 2000000000 + releaseRunNumber",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set monotonic versionCode")

source, count = re.subn(
    r'versionName\\s+"[^"]+"',
    'versionName "26.$' + "{2000000000 + releaseRunNumber}" + '"',
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set versionName")

path.write_text(source, encoding="utf-8")
print("FIX535: versionCode = 2000000000 + releaseRunNumber")
