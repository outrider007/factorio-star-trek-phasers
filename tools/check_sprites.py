#!/usr/bin/env python3
"""Checks every sprite sheet in config/visuals.lua against the PNG on disk (Factorio refuses to load a sheet
that is smaller than its frame grid) and that every icon has the declared size.
Run: python3 tools/check_sprites.py   (needs lua5.4 on PATH)"""
import json
import math
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DUMP = r'''
package.path = "./?.lua;" .. package.path
local v = require("config.visuals")
local out = {}
local function esc(s) return '"' .. tostring(s):gsub('"', '\\"') .. '"' end
for id, s in pairs(v.sprites) do
  out[#out + 1] = string.format('{"id":%s,"file":%s,"w":%d,"h":%d,"frames":%d,"dirs":%d,"ll":%d}', esc(id), esc(s.filename),
    s.width, s.height, s.frame_count or 1, s.direction_count or 1, s.line_length or 0)
end
for id, i in pairs(v.icons) do
  out[#out + 1] = string.format('{"id":%s,"file":%s,"icon":%d}', esc(id), esc(i.path), i.size)
end
for id, snd in pairs(v.sounds) do
  out[#out + 1] = string.format('{"id":%s,"file":%s,"sound":1}', esc(id), esc(snd.filename))
end
print("[" .. table.concat(out, ",") .. "]")
'''


def main():
    res = subprocess.run(["lua5.4", "-e", DUMP], cwd=ROOT, capture_output=True, text=True)
    if res.returncode:
        print(res.stderr); sys.exit(1)
    bad = 0
    for e in sorted(json.loads(res.stdout), key=lambda e: e["id"]):
        path = os.path.join(ROOT, e["file"].replace("__star-trek-phasers__/", ""))
        if not os.path.exists(path):
            print("MISSING", e["id"], path); bad += 1; continue
        if "sound" in e:
            continue
        im = Image.open(path)
        if "icon" in e:
            ok = im.size == (e["icon"], e["icon"])
            need = (e["icon"], e["icon"])
        else:
            n = e["frames"] * e["dirs"]
            ll = e["ll"] or n
            need = (min(n, ll) * e["w"], math.ceil(n / ll) * e["h"])
            ok = im.size[0] >= need[0] and im.size[1] >= need[1]
        print(f"{'ok ' if ok else 'BAD'} {e['id']:20s} {str(im.size):14s} needs {need}")
        bad += not ok
    print("ALL OK" if not bad else f"{bad} PROBLEM(S)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
