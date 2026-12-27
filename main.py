import sys,os
from pathlib import Path
import time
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
    for item in sorted(directory.iterdir(), key=lambda p: p.name + ("/" if p.is_dir() else "")):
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

    while(i < len(content)):
        space_idx = content.find(b" ", i)
        mode = content[i : space_idx].decode()

        bull_idx = content.find(b"\x00",space_idx)
        name = content

def commit_tree(tree_sha, parent_sha, message):
    lines = [f"tree {tree_sha}"]
    if parent_sha is not None:
        lines.append(f"parent {parent_sha}")

    who = f"Priyanshu <priyanshu@example.com> {int(time.time())} +0530"
    lines.append(f"author {who}")
    lines.append(f"committer {who}")

    payload = ("\n".join(lines) + f"\n\n{message}\n").encode()
    return write_obj(payload, "commit", write=True)

def cmd_commit_tree(args):
    usage = "usage: commit-tree <tree> [-p <parent>] -m <message>"
    if not args:
        print(usage)
        sys.exit(1)

    tree_sha, parent_sha, message = args[0], None, None
    i = 1
    while i < len(args):
        if args[i] == "-p" and i + 1 < len(args):
            parent_sha = args[i + 1]
            i += 2
        elif args[i] == "-m" and i + 1 < len(args):
            message = args[i + 1]
            i += 2
        else:
            print(usage)
            sys.exit(1)

    if message is None:
        print(usage)
        sys.exit(1)

    print(commit_tree(tree_sha, parent_sha, message))

def update_ref(ref_path, sha):
    full_pathh = Path("sandbox/.git") / ref_path
    full_pathh.parent.mkdir(parents = True, exist_ok = True)
    full_pathh.write_text(f"{sha}\n" , newline = "\n")

def cmd_update_ref(args):
    if len(args) != 2:
        print("usage: update-ref <ref> <sha>")
        sys.exit(1)
    ref_path , sha = args
    if len(sha) != 40:
        print("fatal : not a vlaid sha put down")
        sys.exit(1)

    update_ref(ref_path, sha)

def get_head_commit():
    head = Path("sandbox/.git/HEAD").read_text().strip()
    ref_file = Path("sandbox/.git") / head.removeprefix("ref: ")
    if not ref_file.exists():
        return None
        
    return ref_file.read_text().strip()

def commit(message):
    tree_sha = borg_write_tree(Path("sandbox"))
    if not tree_sha:
        print("nothing to commit")

    parent_sha = get_head_commit()
    sha = commit_tree(tree_sha, parent_sha, message)
    update_ref("refs/head/main", sha)
    print(sha)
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
    elif command == "commit-tree":
        cmd_commit_tree(args)
    elif command == "update-ref":
        update_ref(args[0],args[1])
    elif command == "commit":
        if len(args) != 2 or args[0] != "-m":
            print('usage: commit -m "message"')
            sys.exit(1)
        commit(args[1])
    else:
        print("unknown command: ",command)
    


if __name__ == "__main__":
    main()