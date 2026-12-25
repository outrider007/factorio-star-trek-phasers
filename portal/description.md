# Star Trek Phasers

Set phasers to **stun**, **kill** or **disintegrate**! Hand phasers (Type-1, 2, 3), a photon torpedo launcher,
a phaser overload grenade and a phaser tower for Factorio 2.0. Made for fun rather than tight balance,
and designed to fit **Space Exploration** and **Krastorio 2** (both optional).

## Weapons
| Item | Notes |
|---|---|
| **Type-1 hand phaser** | small and handy, stun / kill |
| **Type-2 phaser pistol** | stun / kill / disintegrate |
| **Type-3 compression phaser rifle** | long range, high damage, all modes |
| **Photon torpedo launcher** + torpedoes | big splash damage |
| **Phaser overload grenade** | a deliberately overloaded phaser, thrown |
| **Phaser tower** | electric, no ammo, custom 3D-rendered sprite |

Hold a phaser and press **Alt+R** to switch the mode. The current mode is shown on screen.

## Modes
- **Stun** – low damage, the target is slowed down.
- **Heat / Kill** – full damage.
- **Disintegrate** – heavy damage with a small splash, and the target vaporises.

## Ammo – no extra equipment needed
- **Phaser cell** – a craftable consumable.
- **Armor grid energy** – with an empty ammo slot the phaser draws energy from the batteries in your armor's
  equipment grid. Works with vanilla, Krastorio 2 and Space Exploration suits.

## Research
`Phasers` → `Compression phasers` → `Photon torpedoes and phaser arrays`.
With **Space Exploration** the whole chain is cheap and uses only the **Space science pack**,
so you get phasers right after reaching Nauvis orbit. Without SE vanilla science packs are used.

## Settings
Everything is configurable in the startup settings: damage, range and cooldown of every weapon, splash radii,
tower stats and power, cell capacity, grid energy use, stun/disintegrate multipliers, research and recipe cost
multipliers, and beam colour style (**TOS** blue, **TNG** orange, **Voyager** red-orange – default).
Energy weapon damage research boosts phasers too.

## Multiplayer
Fully deterministic, all state is in `storage`, safe for servers.

## Languages
All **50 languages** of Factorio 2.0. Star Trek terms follow the Memory Alpha language editions where they exist.
Translations were not done by professional translators – corrections are very welcome
(see the source repository).

### Klingon (optional, just for fun)
Two startup settings switch item, technology and mode names to **tlhIngan Hol**, with the name in your own language
in brackets, e.g. `pu'HIch (Type-2 phaser pistol)`.
- *Klingon names* – real dictionary words (`pu'` phaser, `pu'HIch` phaser pistol, `pu'beH` phaser rifle,
  `peng` torpedo).
- *Experimental Klingon* – the author's own unverified compounds.

Vocabulary: Klingonska Akademien's Klingon Pocket Dictionary (CC BY-SA 3.0).

## Custom graphics and sounds
All art and sounds are original and generated procedurally. Every sprite, icon and sound path is in
`config/visuals.lua`, so it is easy to swap in your own.

## Compatibility
- Factorio 2.0
- Space Exploration 0.7.x, Krastorio 2 2.0.x – optional, supported

---
*Star Trek is a trademark of its owner. This is an unofficial fan mod with original art and sounds.*
*License: MIT.*
