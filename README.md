# Borg

A mini Git clone written in Python to learn how Git works internally.

> **Note:** Borg is a learning project, not a replacement for Git. The repository path is hardcoded to `sandbox/.git`, so it only works on the `sandbox` test folder. Don’t use it on real work.

## How it works

```
HEAD → branch → commit → tree → blobs
                  ↓
            parent commit
```

Borg writes objects in Git’s own format (header, SHA-1, zlib), so real Git can read them.

## Commands

| Command | What it does |
|---|---|
| `init` | Creates `sandbox/.git` |
| `hash-object [-w] <file>` | Hashes a file, and saves it with `-w` |
| `cat-file <-t\|-p> <sha>` | Shows an object’s type or content |
| `write-tree` | Saves the `sandbox` folder as a tree |
| `commit-tree <tree> [-p <parent>] -m <msg>` | Creates a commit object |
| `update-ref <ref> <sha>` | Points a branch at a commit |
| `commit -m <msg>` | Snapshots, commits and moves `main` |

## Try it

Requires Git and Python (developed on 3.14, Windows PowerShell). No third-party packages. Run from the project root.

```powershell
python main.py init
Set-Content sandbox\a.txt "hello"
python main.py commit -m "first"
Set-Content sandbox\a.txt "hello again"
python main.py commit -m "second"
git -C sandbox log
```

Run `init` before using `git -C sandbox`. Without `sandbox/.git`, Git would use the project’s own repository instead.

## Limitations

- No staging area: `commit` snapshots the whole `sandbox` folder, so `git status` may look odd.
- Only the `main` branch is used by `commit`.
- Author name and email are hardcoded, and the timezone is fixed at `+0530`.
- `cat-file -p` does not work on tree objects yet.
- No `checkout`, `merge`, `push` or `pull`.

## Roadmap

- [ ] `log`
- [ ] `ls-tree`
- [ ] Find the repository from any folder instead of hardcoding it
