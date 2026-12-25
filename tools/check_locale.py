#!/usr/bin/env python3
"""Checks that every user-visible name/description has a key in locale/<lang>/fazery.cfg for all languages.
Run: python3 tools/check_locale.py   (needs lua5.4 on PATH). Exit code 1 if anything is missing/duplicated."""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LANGS = sorted(d for d in os.listdir(os.path.join(ROOT, "locale")) if os.path.isdir(os.path.join(ROOT, "locale", d)))


def parse(lang):
    path = os.path.join(ROOT, "locale", lang, "fazery.cfg")
    sections, cur, problems = {}, None, []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith(";") or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[([^\]]+)\]", line.strip())
        if m:
            cur = m.group(1)
            sections.setdefault(cur, {})
            continue
        if "=" not in line:
            problems.append(f"{lang}:{i}: line without '=': {line!r}")
            continue
        k, v = line.split("=", 1)
        if cur is None:
            problems.append(f"{lang}:{i}: key outside a section: {k}")
        elif k in sections[cur]:
            problems.append(f"{lang}:{i}: duplicate key {cur}.{k}")
        sections.setdefault(cur, {})[k] = v
    return sections, problems


def protos():
    env = dict(os.environ, DUMP_PROTOS="1")
    out = subprocess.run(["lua5.4", "tools/mock_data_stage.lua", "se"], cwd=ROOT, capture_output=True, text=True, env=env)
    if out.returncode:
        print(out.stderr); sys.exit(1)
    items, settings = [], []
    for line in out.stdout.splitlines():
        p = line.split("\t")
        if p[0] == "PROTO":
            items.append((p[1], p[2], p[3] == "true"))
        elif p[0] == "SETTING":
            settings.append(p[1])
    return items, settings


def main():
    items, settings = protos()
    need = {"mod-name": ["star-trek-phasers"], "mod-description": ["star-trek-phasers"], "controls": ["fazery-cycle-mode"]}
    section_of = {"ammo": "item-name", "gun": "item-name", "capsule": "item-name", "item": "item-name",
                  "technology": "technology-name", "ammo-category": "ammo-category-name", "electric-turret": "entity-name", "corpse": "entity-name"}
    for typ, name, hidden in items:
        if hidden or typ not in section_of:
            continue
        need.setdefault(section_of[typ], []).append(name)
        if typ == "technology":
            need.setdefault("technology-description", []).append(name)
    for s in settings:
        need.setdefault("mod-setting-name", []).append(s)
    need.setdefault("fazery-mode", []).extend(["stun", "kill", "disintegrate", "changed"])
    # string setting values
    for v in ("tos", "tng", "voyager"):
        need.setdefault("string-mod-setting", []).append(f"fazery-beam-style-{v}")
    bad = 0
    for lang in LANGS:
        sec, problems = parse(lang)
        for p in problems:
            print("PROBLEM", p); bad += 1
        for s, keys in need.items():
            for k in keys:
                if k not in sec.get(s, {}):
                    print(f"MISSING {lang}: [{s}] {k}"); bad += 1
        extra = [(s, k) for s, d in sec.items() for k in d if (s, k) not in {(a, b) for a, bs in need.items() for b in bs}]
        for s, k in extra:
            print(f"unused  {lang}: [{s}] {k}")
    # Klingon sections: every prototype in config/klingon.lua needs a key in both [fazery-tlh] and [fazery-tlh-x]
    ids = subprocess.run(["lua5.4", "-e", 'package.path="./?.lua;"..package.path;'
                          'for _,e in ipairs(require("config.klingon")) do print(e[2]) end'],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    kl = {}
    cur = None
    for line in open(os.path.join(ROOT, "locale", "en", "fazery-klingon.cfg"), encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        m = re.fullmatch(r"\[([^\]]+)\]", line)
        if m:
            cur = m.group(1); kl[cur] = {}
        elif "=" in line:
            kl[cur][line.split("=", 1)[0]] = 1
    for sec in ("fazery-tlh", "fazery-tlh-x"):
        for i in ids:
            if i not in kl.get(sec, {}):
                print(f"MISSING klingon: [{sec}] {i}"); bad += 1
    for sec in ("fazery-mode-tlh", "fazery-mode-tlh-x"):
        for k in ("stun", "kill", "disintegrate", "changed"):
            if k not in kl.get(sec, {}):
                print(f"MISSING klingon: [{sec}] {k}"); bad += 1
    print("LOCALE OK" if not bad else f"{bad} PROBLEM(S)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
