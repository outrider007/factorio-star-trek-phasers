# Star Trek Phasers (`fazery`)

**CS** [Česky](#česky) · **EN** [English](#english)

## English
Star Trek phasers, a photon torpedo launcher, an overload grenade and a phaser tower for Factorio 2.0.
Made for fun (not tightly balanced) and designed to work alongside **Krastorio 2** and **Space Exploration**.

### Weapons
| Item | Notes |
|---|---|
| Type-1 hand phaser | weak, short range, modes: stun / heat |
| Type-2 phaser pistol | modes: stun / heat / disintegrate |
| Type-3 compression phaser rifle | long range, high damage |
| Photon torpedo launcher + torpedo | splash damage |
| Phaser overload grenade | thrown, explodes |
| Phaser tower | electric, no ammo |

Hold a phaser and press **Alt+R** to cycle the mode; the current mode is shown on screen.

### Ammo
- **Phaser cell** – craftable consumable (shots per cell in settings).
- **Armor grid energy** – if the ammo slot is empty, a charge is drawn from the battery equipment in your armor's
  grid. Works with any armor with a grid (vanilla, Krastorio 2, Space Exploration suits); no extra module needed.

### Research
`Phasers` → `Compression phasers` → `Photon torpedoes and phaser arrays`.
With Space Exploration the chain is unlocked by the **Space science pack** (right after reaching Nauvis orbit).

### Settings (startup)
Beam style (TOS blue / TNG orange / Voyager red-orange), research and recipe cost multipliers, damage / range /
cooldown per weapon, torpedo and grenade splash radius, tower damage, range, cooldown and power, cell capacity,
grid ammo, stun / disintegrate damage multipliers, stun duration and disintegrate splash radius.
Damage values are the damage per shot. Energy weapon (laser) damage research also boosts phasers.

### Modes
- **Stun** – low damage, slows the target.
- **Heat / Kill** – normal damage.
- **Disintegrate** – high damage, splash to nearby enemies, vaporises the target.

### Multiplayer
Deterministic: state in `storage`, everything via events, no client-only code.

### Languages
All 50 languages supported by Factorio 2.0. Star Trek terms follow the Memory Alpha language editions where they exist
(e.g. Czech "phaser", Dutch "faser", Brazilian Portuguese "fêiser", Japanese フェイザー); see `tools/locale_terms.py`.
Translations were made without a professional translator, so especially the rarer languages may contain mistakes;
corrections are welcome (edit `tools/locale_data_*.py` or `tools/locale_terms.py` and run `python3 tools/gen_locales.py`).
Missing text falls back to English.

### Klingon (optional, for fun)
Factorio has no Klingon language, so it is offered as two startup settings:
- **Klingon names (tlhIngan Hol)** - shows Klingon names for weapons, technologies and modes using real entries of the
  Klingon dictionary (`pu'` = phaser, `pu'HIch` = phaser pistol, `pu'beH` = phaser rifle, `pu'DaH` = phaser banks,
  `peng` = torpedo), with the name in your own language in brackets.
- **Experimental Klingon** - needs the setting above. Uses the author's own compounds built from dictionary words
  (e.g. `pu'Hom` = small phaser), which are NOT verified and may be ungrammatical.
Vocabulary: Klingonska Akademien's Klingon Pocket Dictionary (CC BY-SA 3.0), http://klingonska.org/dict/.
Please help improve `locale/en/fazery-klingon.cfg`.

### Customising the look and sound
All icon, sprite-sheet, sound and beam-colour references are in `config/visuals.lua`. Generators (not shipped in
the mod zip): `tools/gen_icons.py` (icons), `tools/gen_fx.py` (beams, explosions, effects), `tools/gen_tower.py`
(3D tower model), `tools/gen_sounds.py` (sounds). Or simply replace a PNG / OGG with one of the same frame grid.

### Compatibility
Tested logic against Krastorio 2 2.0.19 and Space Exploration 0.7.57 (Factorio 2.0.77). Optional dependencies only.

### Star Trek canon notes
Phaser modes and appearance follow TNG/Voyager; the torpedo launcher is a ground-based stylisation of a ship weapon.
Star Trek is a trademark of its owner; this is an unofficial fan mod with original art.

## Česky
Fazery ze Star Treku, odpalovač fotonových torpéd, přetížený granát a fazerová věž pro Factorio 2.0.
Hra pro zábavu (ne přesně vybalancovaná), navržená pro **Krastorio 2** a **Space Exploration**.

### Zbraně
Ruční fazer Type-1, fazerová pistole Type-2, kompresní puška Type-3, odpalovač fotonových torpéd (splash damage),
přetížený granát a fazerová věž (elektrická, bez munice).
Drž fazer a stiskni **Alt+R** pro přepnutí režimu (stun / žár / dezintegrace). Aktuální režim se zobrazí na obrazovce.

### Munice
- **Fazerový článek** – vyrobitelný spotřební předmět (počet výstřelů v nastavení).
- **Energie z gridu zbroje** – je-li slot munice prázdný, odebere se náplň z baterií v gridu zbroje. Funguje s každou
  zbrojí s gridem (vanilla, Krastorio 2, SE obleky), žádný další modul není potřeba.

### Výzkum
`Fazery` → `Kompresní fazery` → `Fotonová torpéda a fazerová pole`. Se Space Exploration se odemykají
**Space science pack** (hned po příchodu na orbitu Nauvisu).

### Nastavení
Styl paprsku (TOS modrý / TNG oranžový / Voyager červenooranžový), násobiče cen, poškození, dosah a rychlost střelby
zbraní, poloměr výbuchu torpéda a granátu, parametry věže, kapacita článku, energie z gridu, násobiče poškození
pro stun a dezintegraci, délka omráčení a poloměr dezintegrace. Poškození je vždy za jeden výstřel.
Výzkum poškození energetických zbraní (laser) posiluje i fazery.

### Režimy
- **Stun** – malé poškození, zpomalí cíl.
- **Žár / Zabít** – normální poškození.
- **Dezintegrace** – vysoké poškození, zasáhne i okolí a cíl se vypaří.

### Server
Deterministický: stav v `storage`, vše přes eventy, žádný kód jen pro klienta.

### Jazyky
Všech 50 jazyků, které Factorio 2.0 podporuje. Termíny ze Star Treku odpovídají jazykovým verzím Memory Alpha, kde
existují (např. česky „phaser", nizozemsky „faser", brazilsky „fêiser", japonsky フェイザー); viz `tools/locale_terms.py`.
Překlady vznikly bez profesionálního překladatele, zvlášť u vzácnějších jazyků mohou obsahovat chyby; opravy jsou vítané
(uprav `tools/locale_data_*.py` nebo `tools/locale_terms.py` a spusť `python3 tools/gen_locales.py`).
Chybějící text se zobrazí anglicky.

### Klingonština (volitelně, pro zábavu)
Factorio klingonštinu nezná, proto jsou dvě nastavení modu:
- **Klingonské názvy (tlhIngan Hol)** - ukáže klingonské názvy zbraní, technologií a režimů ze skutečného klingonského
  slovníku (`pu'` = phaser, `pu'HIch` = phaserová pistole, `pu'beH` = phaserová puška, `pu'DaH` = phaserové baterie,
  `peng` = torpédo), s názvem ve tvém jazyce v závorce.
- **Experimentální klingonština** - funguje spolu s předchozím. Používá autorovy vlastní složeniny ze slovníkových slov
  (např. `pu'Hom` = malý phaser), které NEJSOU ověřené a mohou být gramaticky špatně.
Slovní zásoba: Klingon Pocket Dictionary od Klingonska Akademien (CC BY-SA 3.0), http://klingonska.org/dict/.
Pomozte vylepšit `locale/en/fazery-klingon.cfg`.

### Úpravy vzhledu a zvuku
Cesty k ikonám, spritům, zvukům a barvám paprsku jsou v `config/visuals.lua`. Generátory (nejsou v zipu modu):
`tools/gen_icons.py` (ikony), `tools/gen_fx.py` (paprsky, výbuchy, efekty), `tools/gen_tower.py` (3D model věže),
`tools/gen_sounds.py` (zvuky). Nebo stačí vyměnit PNG / OGG za soubor se stejnou mřížkou snímků.

### Lore
Režimy a vzhled fazerů vycházejí z TNG/Voyageru; odpalovač torpéd je pozemní stylizace lodní zbraně.
Star Trek je ochranná známka svého vlastníka; jde o neoficiální fanouškovský mod s originální grafikou.

## License / Licence
MIT, see `LICENSE`. Author: outrider007. Star Trek is a trademark of its owner; unofficial fan mod.
MIT, viz `LICENSE`. Autor: outrider007. Star Trek je ochranná známka svého vlastníka; neoficiální fanouškovský mod.
