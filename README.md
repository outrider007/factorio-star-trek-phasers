# Star Trek Phasers – Factorio 2.0 / 2.1 mod

**🇨🇿 [Česká verze](README.cs.md)** · [Mod portal](https://mods.factorio.com/mod/star-trek-phasers) · [FAQ](portal/FAQ.md)

Set phasers to **stun**, **kill** or **disintegrate**! Hand phasers, a photon torpedo launcher, a phaser overload
grenade and a phaser tower for Factorio 2.0 and 2.1. Made for fun rather than tight balance and designed to fit
**Space Exploration** and **Krastorio 2** (both optional).

## Weapons
| Item | Notes |
|---|---|
| Type-1 hand phaser | small and handy, modes: stun / kill |
| Type-2 phaser pistol | modes: stun / kill / disintegrate |
| Type-3 compression phaser rifle | long range, high damage, all modes |
| Photon torpedo launcher + photon torpedo | big splash damage |
| Phaser overload grenade | a deliberately overloaded phaser, thrown |
| Phaser tower | electric, no ammo, custom 3D-rendered sprite |

Hold a phaser and press **Alt+V** to cycle the mode; the current mode is shown on screen.

## Modes
- **Stun** – low damage, slows the target.
- **Heat / Kill** – full damage.
- **Disintegrate** – heavy damage, splash to nearby enemies, the target vaporises.

## Ammo – no extra equipment needed
- **Phaser cell** – craftable consumable (shots per cell in settings).
- **Armor grid energy** – if you have no phaser cells, a charge is drawn from the battery equipment in your armor's
  grid. Works with any armor with a grid (vanilla, Krastorio 2, Space Exploration suits).

## Research
`Phasers` → `Compression phasers` → `Photon torpedoes and phaser arrays`.
With Space Exploration the chain costs only the **Space science pack** (right after reaching Nauvis orbit).
Without SE vanilla science packs are used.

## Settings (startup)
Beam style (TOS blue / TNG orange / Voyager red-orange – default), research and recipe cost multipliers,
damage / range / cooldown per weapon, torpedo and grenade splash radius, tower damage, range, cooldown and power,
cell capacity, grid ammo, stun / disintegrate damage multipliers, stun duration and disintegrate splash radius.
Damage values are per shot. Energy weapon (laser) damage research also boosts phasers.

## Multiplayer
Deterministic: state in `storage`, everything via events, no client-only code. Safe for servers.

## Languages
All 50 languages supported by Factorio. Star Trek terms follow the Memory Alpha language editions where they exist
(e.g. Czech "phaser", Dutch "faser", Brazilian Portuguese "fêiser", Japanese フェイザー); see `tools/locale_terms.py`.
Translations were made without a professional translator, so especially the rarer languages may contain mistakes.
Corrections are welcome: edit `tools/locale_data_*.py` or `tools/locale_terms.py` and run
`python3 tools/gen_locales.py` (English and Czech are hand-written in `locale/en` and `locale/cs`).

### Klingon (optional, for fun)
Factorio has no Klingon language, so it is offered as two startup settings:
- **Klingon names (tlhIngan Hol)** – Klingon names for weapons, technologies and modes from real Klingon dictionary
  entries (`pu'` = phaser, `pu'HIch` = phaser pistol, `pu'beH` = phaser rifle, `pu'DaH` = phaser banks,
  `peng` = torpedo), with the name in your own language in brackets, e.g. `pu'HIch (Type-2 phaser pistol)`.
- **Experimental Klingon** – needs the setting above. Uses the author's own compounds built from dictionary words
  (e.g. `pu'Hom` = small phaser), which are NOT verified and may be ungrammatical.

Vocabulary: Klingonska Akademien's Klingon Pocket Dictionary (CC BY-SA 3.0), http://klingonska.org/dict/.
Improvements to `locale/en/fazery-klingon.cfg` are welcome.

## Customising the look and sound
All art and sounds are original and generated procedurally. Every icon, sprite sheet, sound and beam colour is
referenced from `config/visuals.lua`. Generators (not shipped in the mod zip): `tools/gen_icons.py` (icons),
`tools/gen_fx.py` (beams, explosions, effects), `tools/gen_tower.py` (3D tower model), `tools/gen_sounds.py` (sounds).
Or simply replace a PNG / OGG with one of the same frame grid.

## Development
```bash
luacheck .                                # static check
lua5.4 tools/mock_data_stage.lua se       # data stage smoke test (with SE compat)
lua5.4 tools/mock_fire_test.lua           # weapon logic test
python3 tools/check_sprites.py            # sprite sheet sizes
python3 tools/check_locale.py             # all 50 locales complete
tools/real_test.sh                        # fires every weapon in the real Factorio 2.0 and 2.1 headless servers
python3 tools/build.py                    # -> dist/: 0.6.x for Factorio 2.0 and 0.7.x for Factorio 2.1
```
Internal prototype names use the prefix `fazery-` (Czech for "phasers").

## Compatibility
Factorio 2.0 (mod versions 0.6.x) and Factorio 2.1 (mod versions 0.7.x), built from the same source; the game offers the
right one by itself. Space Exploration 0.7.x and Krastorio 2 2.0.x / 2.1.x are optional dependencies.

## Star Trek canon notes
Phaser modes and appearance follow TNG/Voyager; the torpedo launcher is a ground-based stylisation of a ship weapon.

## License
MIT, see `LICENSE`. Author: outrider007.
Star Trek is a trademark of its owner; this is an unofficial fan mod with original art and sounds.
