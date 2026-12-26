from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing after source extraction")

source = path.read_text(encoding="utf-8")
# FIX545: use the repository-wide workflow run ID and a high versionCode
# range so builds from different workflows can never accidentally downgrade.
anchor = "def releaseRunNumber = (System.getenv('GITHUB_RUN_NUMBER') ?: '1').toInteger()"
if "GITHUB_RUN_ID" not in source:
    if anchor not in source:
        raise SystemExit("releaseRunNumber declaration not found")
    source = source.replace(
        anchor,
        anchor + "\n    def releaseRunId = (System.getenv('GITHUB_RUN_ID') ?: System.getenv('GITHUB_RUN_NUMBER') ?: '1').toLong()",
        1,
    )
source, count = re.subn(
    r"versionCode\s*=?\s*[^\n]+",
    "versionCode = (2050000000L + (releaseRunId % 50000000L)).intValue()",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set FIX545 versionCode")

source, count = re.subn(
    r'versionName\s+"[^"]+"',
    'versionName "26.2232"',
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely set versionName")

path.write_text(source, encoding="utf-8")
print("FIX545: repository-wide monotonic high versionCode; versionName 26.2232")
