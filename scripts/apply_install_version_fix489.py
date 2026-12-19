from pathlib import Path

p=Path("app/build.gradle")
if not p.is_file():
    raise SystemExit("app/build.gradle missing")
s=p.read_text(encoding="utf-8")
old="versionCode 1000 + releaseRunNumber"
new="versionCode 2000 + releaseRunNumber"
if old in s:
    s=s.replace(old,new,1)
elif new not in s:
    raise SystemExit("Expected versionCode expression not found; refusing unsafe edit")
old_name='versionName "26.${releaseRunNumber}"'
new_name='versionName "27.${releaseRunNumber}"'
if old_name in s:
    s=s.replace(old_name,new_name,1)
elif new_name not in s:
    raise SystemExit("Expected versionName expression not found; refusing unsafe edit")
p.write_text(s,encoding="utf-8")
print("FIX489 applied: versionCode 2000 + releaseRunNumber; versionName 27.x.")
