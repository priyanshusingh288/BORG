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

def cmd_hash_object(args):
    write = "-w" in args
    files = [a for a in args if a != "-w"]

    if not files:
        print("usage: borg hash-object [-w] <file>")
        sys.exit(1)

    data = Path(files[0]).read_bytes()
    sha = write_obj(data, "blob", write)
    print(sha)

def read_object(sha : str):
    path = Path("sandbox/.git/objects") / sha[:2] / sha[2:]
    raw =zlib.decompress(path.read_bytes())
    header,content = raw.split(b"\x00", 1)
    object_type = header.decode().split(" ")[0]

    return object_type , content

def cmd_cat_file(args):
    if len(args) < 2:
        print("usage: borg cat-file <-p|-t> <sha>")
        sys.exit(1)

    flag = args[0]
    sha = args[1]
    object_type, content = read_object(sha)

    if flag == "-t":
        print(object_type)
    elif flag == "-p":
        print(content.decode())
    else:
        print(f"unknown flag: {flag}")
        sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <init|hash-object|cat-file> [args]")
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    if command == "init":
        cmd_init()
    elif command == "hash-object":
        cmd_hash_object(args)
    elif command == "cat-file":
        cmd_cat_file(args)
    else:
        print("unknown command: ",command)
    


if __name__ == "__main__":
    main()