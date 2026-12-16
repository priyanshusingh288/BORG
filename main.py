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

def borg_write_tree(directory: Path) -> str:
    entries = b""
    for item in sorted(directory.iterdir(), key = lambda p:p.name):
        if item.name == ".git":
           continue

        if item.is_file():
            data = item.read_bytes()
            sha = write_obj(data, "blob", write = True)
            mode = "100644"

        elif item.is_dir():
            sha2 = borg_write_tree(item)
            if not sha2:
                continue

            sha = sha2
            mode = "40000"
        else:
            continue
        entries += f"{mode} {item.name}\0".encode() + bytes.fromhex(sha)
    if not entries:
        return ""

    return write_obj(entries, "tree" , write = True)

def cmd_ls_tree(args: list[str]) -> None:
    if not args:
        print("Usage: python main.py ls-tree <tree-sha>")
        sys.exit(1)

    sha = args[0]
    obj_type, content = read_object(sha)

    if obj_type != "tree":
        print(f"fatal: not a tree object (got {obj_type})")
        sys.exit(1)

    i = 0
    while i < len(content):
        space_idx = content.find(b" ", i)
        mode = content[i:space_idx].decode()

        null_idx = content.find(b"\x00", space_idx)
        name = content[space_idx + 1 : null_idx].decode()

        raw_sha = content[null_idx + 1 : null_idx + 21]
        sha_hex = raw_sha.hex()

        entry_type = "tree" if mode == "40000" else "blob"
        print(f"{mode.zfill(6)} {entry_type} {sha_hex}\t{name}")

        i = null_idx + 21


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
    elif command == "write-tree":
        print(borg_write_tree(Path("sandbox")))
    elif command == "ls-tree":
        cmd_ls_tree(args)
    else:
        print("unknown command: ",command)
    


if __name__ == "__main__":
    main()