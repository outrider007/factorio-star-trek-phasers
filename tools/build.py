#!/usr/bin/env python3
"""Builds dist/<name>_<version>.zip with the folder layout Factorio / the mod portal expects.

One zip can only support one major Factorio version, so the same source is built once per target:
0.6.x for Factorio 2.0 (as written in info.json) and 0.7.x for Factorio 2.1, with the same patch number.
Usage: python3 tools/build.py [2.0] [2.1] [--out DIR]   (default: both)"""
import json, os, sys, zipfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGETS = {"2.0": "0.6", "2.1": "0.7"}
skip_dirs = {"tools", "dist", ".git", "portal", "__pycache__", ".claude"}
skip_files = {".luacheckrc", ".gitignore", "CLAUDE.md"}

args = sys.argv[1:]
out_dir = os.path.join(root, "dist")
if "--out" in args:
    i = args.index("--out")
    out_dir = args[i + 1]
    del args[i:i + 2]
unknown = [a for a in args if a not in TARGETS]
if unknown:
    sys.exit(f"unknown target {unknown}, use {list(TARGETS)}")
os.makedirs(out_dir, exist_ok=True)

for target in args or TARGETS:
    info = json.load(open(os.path.join(root, "info.json"), encoding="utf-8"))
    info["version"] = TARGETS[target] + "." + info["version"].split(".")[2]
    info["factorio_version"] = target
    info["dependencies"] = [f"base >= {target}.0" if d.startswith("base ") else d for d in info["dependencies"]]
    name = f"{info['name']}_{info['version']}"
    out = os.path.join(out_dir, name + ".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in skip_dirs]
            for f in files:
                if f in skip_files: continue
                p = os.path.join(d, f)
                rel = os.path.relpath(p, root)
                if rel == "info.json":
                    z.writestr(os.path.join(name, rel), json.dumps(info, indent=2, ensure_ascii=False) + "\n")
                else:
                    z.write(p, os.path.join(name, rel))
    print(out)
