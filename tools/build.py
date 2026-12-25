#!/usr/bin/env python3
"""Builds ../dist/fazery_<version>.zip with the folder layout Factorio / the mod portal expects."""
import json, os, zipfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
info = json.load(open(os.path.join(root, "info.json")))
name = f"{info['name']}_{info['version']}"
skip_dirs = {"tools", "dist", ".git", "portal", "__pycache__", ".claude"}
skip_files = {".luacheckrc", ".gitignore", "CLAUDE.md"}
os.makedirs(os.path.join(root, "dist"), exist_ok=True)
out = os.path.join(root, "dist", name + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in skip_dirs]
        for f in files:
            if f in skip_files: continue
            p = os.path.join(d, f)
            z.write(p, os.path.join(name, os.path.relpath(p, root)))
print(out)
