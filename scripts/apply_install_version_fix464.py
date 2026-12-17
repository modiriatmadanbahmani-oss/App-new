from pathlib import Path
import re

p=Path("app/build.gradle")
if not p.is_file():
    raise SystemExit("app/build.gradle not found after source extraction")
s=p.read_text(encoding="utf-8")
old="versionCode 72 + releaseRunNumber"
new="versionCode 1000 + releaseRunNumber"
if old in s:
    s=s.replace(old,new,1)
elif new not in s:
    raise SystemExit("Unexpected versionCode expression; refusing unsafe edit")
s2=re.sub(r'versionName\s+"[^"]+"', 'versionName "26.\u0024{releaseRunNumber}"', s, count=1)
if s2==s and 'versionName "26.\u0024{releaseRunNumber}"' not in s:
    raise SystemExit("Could not update versionName")
p.write_text(s2,encoding="utf-8")
m=re.search(r'versionCode\s+([^\n]+)',s2)
n=re.search(r'versionName\s+"([^"]+)"',s2)
print("FIX464 install version applied:",m.group(1),n.group(1))
