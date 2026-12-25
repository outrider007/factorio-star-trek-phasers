#!/usr/bin/env python3
"""Builds locale/<lang>/fazery.cfg for every language in tools/locale_data_*.py (en and cs are hand-written).

Each language is a dict with the keys in KEYS. Edit the data file and re-run:  python3 tools/gen_locales.py
Setting names are composed as "<weapon label>: <attribute>" so a language needs ~100 short strings in total.
Anything missing falls back to English in-game, but this script refuses incomplete languages.
"""
import glob
import importlib.util
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYS = """title desc cell t1 t2 t3 lau tor gre tow rem gch n1 n2 n3 d1 d2 d3 stun kill dis chg ctl
dcell dt1 dt2 dt3 dlau dtor dgre dtow dgch lt1 lt2 lt3 ltor lgre ltow lstun ldis lcell lgrid
adm arg acd arad apw adur amul ash aen sbeam sgrid sres srec skl sklx vtos vtng vvoy
ddm drg dcd drad dmul dpw dsh den ddur sdbeam sdgrid sdres sdrec sdcell sdgsh sdstun sddis sdkl sdklx""".split()

# setting id -> (label key, attribute key)
SETTING_NAMES = {}
for w, lk in (("type1", "lt1"), ("type2", "lt2"), ("type3", "lt3")):
    SETTING_NAMES.update({f"{w}-damage": (lk, "adm"), f"{w}-range": (lk, "arg"), f"{w}-cooldown": (lk, "acd")})
SETTING_NAMES.update({
    "torpedo-damage": ("ltor", "adm"), "torpedo-range": ("ltor", "arg"), "torpedo-splash-radius": ("ltor", "arad"),
    "torpedo-cooldown": ("ltor", "acd"), "grenade-damage": ("lgre", "adm"), "grenade-radius": ("lgre", "arad"),
    "tower-damage": ("ltow", "adm"), "tower-range": ("ltow", "arg"), "tower-power-kw": ("ltow", "apw"),
    "tower-cooldown": ("ltow", "acd"), "stun-damage-multiplier": ("lstun", "amul"), "stun-duration": ("lstun", "adur"),
    "disintegrate-damage-multiplier": ("ldis", "amul"), "disintegrate-splash-radius": ("ldis", "arad"),
    "cell-shots": ("lcell", "ash"), "grid-shot-energy-kj": ("lgrid", "aen"), "grid-charge-shots": ("lgrid", "ash"),
})
SETTING_TOP = {"beam-style": "sbeam", "grid-ammo": "sgrid", "research-cost-multiplier": "sres",
               "recipe-cost-multiplier": "srec", "klingon": "skl", "klingon-experimental": "sklx"}
SETTING_DESC_SPECIAL = {"beam-style": "sdbeam", "grid-ammo": "sdgrid", "research-cost-multiplier": "sdres",
                        "recipe-cost-multiplier": "sdrec", "cell-shots": "sdcell", "grid-charge-shots": "sdgsh",
                        "stun-duration": "sdstun", "disintegrate-splash-radius": "sddis", "klingon": "sdkl",
                        "klingon-experimental": "sdklx"}
SETTING_DESC_SUFFIX = [("power-kw", "dpw"), ("energy-kj", "den"), ("multiplier", "dmul"), ("cooldown", "dcd"),
                       ("damage", "ddm"), ("range", "drg"), ("radius", "drad"), ("duration", "ddur"), ("shots", "dsh")]


def _load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def load_data():
    data = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "tools", "locale_data_*.py"))):
        data.update(_load(path).DATA)
    # canon / fan terminology (tools/locale_terms.py): substring replacements, then exact overrides
    terms = _load(os.path.join(ROOT, "tools", "locale_terms.py"))
    for lang, pairs in terms.REPLACE.items():
        for k, v in data[lang].items():
            for a, b in pairs:
                v = v.replace(a, b)
            data[lang][k] = v
    for lang, over in terms.OVERRIDE.items():
        unknown = [k for k in over if k not in KEYS]
        if unknown:
            sys.exit(f"locale_terms.OVERRIDE[{lang}] unknown keys {unknown}")
        data[lang].update(over)
    return data


def setting_ids():
    src = open(os.path.join(ROOT, "settings.lua"), encoding="utf-8").read()
    return re.findall(r'num\("([a-z0-9-]+)"', src) + [m[len("fazery-"):] for m in re.findall(r'name = "(fazery-[a-z0-9-]+)"', src)]


def build(lang, t):
    miss = [k for k in KEYS if k not in t or not str(t[k]).strip()]
    extra = [k for k in t if k not in KEYS]
    if miss or extra:
        sys.exit(f"{lang}: missing {miss} extra {extra}")
    for k, v in t.items():
        if "\n" in v or v != v.strip():
            sys.exit(f"{lang}.{k}: stray whitespace/newline")
    if "__1__" not in t["chg"] or "__2__" not in t["chg"]:
        sys.exit(f"{lang}.chg needs __1__ and __2__")
    L = []
    def sec(name, items):
        L.append(f"[{name}]")
        for k, v in items:
            L.append(f"{k}={v}")
        L.append("")
    sec("mod-name", [("star-trek-phasers", t["title"])])
    sec("mod-description", [("star-trek-phasers", t["desc"])])
    names, descs = [], []
    for sid in setting_ids():
        if sid in SETTING_TOP:
            names.append((f"fazery-{sid}", t[SETTING_TOP[sid]]))
        elif sid in SETTING_NAMES:
            a, b = SETTING_NAMES[sid]
            names.append((f"fazery-{sid}", f"{t[a]}: {t[b]}"))
        else:
            sys.exit(f"no name rule for setting {sid} (update tools/gen_locales.py)")
        if sid in SETTING_DESC_SPECIAL:
            descs.append((f"fazery-{sid}", t[SETTING_DESC_SPECIAL[sid]]))
        else:
            for suf, key in SETTING_DESC_SUFFIX:
                if sid.endswith(suf):
                    descs.append((f"fazery-{sid}", t[key])); break
            else:
                sys.exit(f"no description rule for setting {sid}")
    sec("mod-setting-name", names)
    sec("mod-setting-description", descs)
    sec("string-mod-setting", [("fazery-beam-style-tos", t["vtos"]), ("fazery-beam-style-tng", t["vtng"]),
                               ("fazery-beam-style-voyager", t["vvoy"])])
    sec("fazery-mode", [("stun", t["stun"]), ("kill", t["kill"]), ("disintegrate", t["dis"]), ("changed", t["chg"])])
    sec("item-name", [("fazery-cell", t["cell"]), ("fazery-type1", t["t1"]), ("fazery-type2", t["t2"]),
                      ("fazery-type3", t["t3"]), ("fazery-torpedo-launcher", t["lau"]), ("fazery-torpedo", t["tor"]),
                      ("fazery-overload-grenade", t["gre"]), ("fazery-tower", t["tow"]), ("fazery-grid-charge", t["gch"])])
    sec("item-description", [("fazery-cell", t["dcell"]), ("fazery-type1", t["dt1"]), ("fazery-type2", t["dt2"]),
                             ("fazery-type3", t["dt3"]), ("fazery-torpedo-launcher", t["dlau"]),
                             ("fazery-torpedo", t["dtor"]), ("fazery-overload-grenade", t["dgre"]),
                             ("fazery-tower", t["dtow"]), ("fazery-grid-charge", t["dgch"])])
    sec("entity-name", [("fazery-tower", t["tow"]), ("fazery-tower-remnants", t["rem"])])
    sec("entity-description", [("fazery-tower", t["dtow"])])
    sec("technology-name", [("fazery-phasers", t["n1"]), ("fazery-compression-phasers", t["n2"]),
                            ("fazery-photon-weapons", t["n3"])])
    sec("technology-description", [("fazery-phasers", t["d1"]), ("fazery-compression-phasers", t["d2"]),
                                   ("fazery-photon-weapons", t["d3"])])
    sec("ammo-category-name", [("fazery-cell", t["cell"]), ("fazery-torpedo", t["tor"])])
    sec("controls", [("fazery-cycle-mode", t["ctl"])])
    return "\n".join(L)


def main():
    data = load_data()
    for lang, t in sorted(data.items()):
        out = os.path.join(ROOT, "locale", lang)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "fazery.cfg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build(lang, t))
    print(f"{len(data)} languages written:", " ".join(sorted(data)))


if __name__ == "__main__":
    main()
