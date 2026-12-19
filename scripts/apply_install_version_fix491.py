from pathlib import Path
import re

path = Path("app/build.gradle")
if not path.is_file():
    raise SystemExit("app/build.gradle missing")

source = path.read_text(encoding="utf-8")
anchor = "def releaseRunNumber = (System.getenv('GITHUB_RUN_NUMBER') ?: '1').toInteger()"
if "GITHUB_RUN_ID" not in source:
    if anchor not in source:
        raise SystemExit("Expected releaseRunNumber declaration not found; refusing unsafe edit")
    source = source.replace(
        anchor,
        anchor + "\n    // FIX491: use repository-wide GitHub run ID shared by all workflows.\n"
        + "    def releaseRunId = (System.getenv('GITHUB_RUN_ID') ?: System.getenv('GITHUB_RUN_NUMBER') ?: '1').toLong()",
        1,
    )

source, count = re.subn(
    r"versionCode\s+[^\n]+",
    "versionCode = (1000000000L + (releaseRunId % 1000000000L)).intValue()",
    source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not safely replace versionCode")

path.write_text(source, encoding="utf-8")
print("FIX491 applied: versionCode now uses repository-wide GITHUB_RUN_ID; versionName unchanged.")
