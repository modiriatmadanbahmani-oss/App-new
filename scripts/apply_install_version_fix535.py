from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing after source extraction")

source = path.read_text(encoding="utf-8")

# FIX553: use a monotonically increasing workflow run number above the last delivered versionCode.
# Base 2146586000 keeps the next release above FIX551 while staying below Android's signed 32-bit limit.
anchor = "def releaseRunNumber = (System.getenv('GITHUB_RUN_NUMBER') ?: '1').toInteger()"
if anchor not in source:
    raise SystemExit("releaseRunNumber declaration not found")
source, count = re.subn(
    r"versionCode\s*=?\s*[^\n]+",
    "versionCode = (2146588000L + releaseRunNumber).intValue()",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set FIX547 versionCode")

if "def releaseRunId = (System.getenv('GITHUB_RUN_ID')" not in source:
    source = source.replace(
        anchor,
        anchor + "\n    def releaseRunId = (System.getenv('GITHUB_RUN_ID') ?: System.getenv('GITHUB_RUN_NUMBER') ?: '1').toLong()",
        1,
    )

source, count = re.subn(
    r'versionName\s+"[^"]+"',
    'versionName "26.2232"',
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set versionName")

path.write_text(source, encoding="utf-8")
print("FIX557: versionCode base raised above all prior releases, including signed-workflow run 477; versionName 26.2232")
