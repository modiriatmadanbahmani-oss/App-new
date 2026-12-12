# FIX436 approved lease-contract patch runner.
# The compressed implementation is split into small payload segments for GitHub API limits.
from pathlib import Path
import base64
import zlib

here = Path(__file__).resolve().parent
payload = "".join((here / f"apply_fix436.payload.a{i}").read_text(encoding="ascii").strip() for i in range(1, 7))
source = zlib.decompress(base64.b64decode(payload))
exec(compile(source, __file__, "exec"), globals(), globals())

# Retry FIX436 release using the corrected idempotent patch payload.
