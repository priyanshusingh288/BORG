import hashlib
import zlib

data = b"hello"

store = b"blob " + str(len(data)).encode() +b"\x00" + data
print(store)

sha = hashlib.sha1(store).hexdigest()
print(sha)

packed = zlib.compress(store)
print(packed)

raw = zlib.decompress(packed)
header, content = raw.split(b"\x00", 1)
print(header)
print(content)

from pathlib import Path

path = Path("sandbox/.git/objects") / sha[:2] / sha[2:]
path.parent.mkdir(parents=True , exist_ok = True)
path.write_bytes(packed)
print("saved to ",path)