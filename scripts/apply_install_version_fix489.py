from pathlib import Path
import re

p=Path("app/build.gradle")
if not p.is_file():
    raise SystemExit("app/build.gradle missing")
s=p.read_text(encoding="utf-8")
s2,n=re.subn(r"versionCode\\s+1000\\s*\\+\\s*releaseRunNumber", "versionCode 2000 + releaseRunNumber", s, count=1)
if n==0 and "versionCode 2000 + releaseRunNumber" not in s:
    raise SystemExit("Expected versionCode expression not found; refusing unsafe edit")
s=s2
s2,n=re.subn(r'versionName\\s+"26\\.\\$\\{releaseRunNumber\\}"', 'versionName "27.${releaseRunNumber}"', s, count=1)
if n==0 and 'versionName "27.${releaseRunNumber}"' not in s:
    raise SystemExit("Expected versionName expression not found; refusing unsafe edit")
s=s2
p.write_text(s,encoding="utf-8")
print("FIX489: versionCode is now 2000 + workflow run number.")
