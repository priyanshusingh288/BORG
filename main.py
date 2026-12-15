import sys
from pathlib import Path
import hashlib
import zlib

def write_obj(data: bytes,obj_type : str ="blob" , write: bool = True) -> str:
    store = f"{obj_type} {len(data)}\x00".encode() + data
    sha = hashlib.sha1(store).hexdigest()

    if write:
        packed = zlib.compress(store)
        path = Path("sandbox/.git/objects") / sha[:2] / sha[2:]
        path.parent.mkdir(parents = True , exist_ok = True)
        path.write_bytes(packed)

    return sha

def cmd_init():
    Path("sandbox/.git/objects").mkdir(parents=True, exist_ok=True)
    Path("sandbox/.git/refs/heads").mkdir(parents=True, exist_ok=True)
    Path("sandbox/.git/HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    print("Initialized empty borg repository in sandbox/.git")


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <init|hash-object|cat-file> [args]")
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    if command == "init":
        cmd_init()
    else:
        print(f"borg: '{command}' is not a borg command.")
        sys.exit(1)


if __name__ == "__main__":
    main()