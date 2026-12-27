# Star Trek Phasers

*🇨🇿 Česká verze je níže / Czech version below.*

Set phasers to **stun**, **kill** or **disintegrate**! Hand phasers (Type-1, 2, 3), a photon torpedo launcher,
a phaser overload grenade and a phaser tower for Factorio 2.0 and 2.1. Made for fun rather than tight balance,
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

Hold a phaser and press **Alt+V** to switch the mode. The current mode is shown on screen.

## Modes
- **Stun** – low damage, the target is slowed down.
- **Heat / Kill** – full damage.
- **Disintegrate** – heavy damage with a small splash, and the target vaporises.

## Ammo – no extra equipment needed
- **Phaser cell** – a craftable consumable.
- **Armor grid energy** – with no phaser cells left the phaser draws energy from the batteries in your armor's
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
All **50 languages** of Factorio. Star Trek terms follow the Memory Alpha language editions where they exist.
Translations were not done by professional translators – corrections are very welcome
(see the [source repository](https://github.com/outrider007/factorio-star-trek-phasers)).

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
- Factorio 2.0 (mod 0.6.x) and 2.1 (mod 0.7.x) – the game picks the right version
- Space Exploration 0.7.x, Krastorio 2 2.0.x / 2.1.x – optional, supported

---

# 🇨🇿 Česky – Star Trek Phasery

Nastav phaser na **omráčení**, **zabití** nebo **dezintegraci**! Ruční phasery, odpalovač fotonových torpéd,
phaserový přetížený granát a phaserová věž pro Factorio 2.0 a 2.1. Pro zábavu, ne pro přesný balanc, navrženo
ke **Space Exploration** a **Krastoriu 2** (obojí volitelné).

## Zbraně
| Předmět | Poznámka |
|---|---|
| **Ruční phaser typ I** | malý a šikovný, omráčení / zabití |
| **Phaserová pistole typ II** | omráčení / zabití / dezintegrace |
| **Kompresní phaserová puška typ III** | velký dosah, vysoké poškození, všechny režimy |
| **Odpalovač fotonových torpéd** + torpéda | velký plošný zásah |
| **Phaserový přetížený granát** | záměrně přetížený phaser na hození |
| **Phaserová věž** | elektrická, bez munice, vlastní 3D sprite |

Drž phaser a stiskni **Alt+V** pro přepnutí režimu, aktuální režim se zobrazí na obrazovce.

## Režimy
- **Omráčení** – malé poškození, cíl zpomalí.
- **Žár / zabití** – plné poškození.
- **Dezintegrace** – vysoké poškození s malým plošným zásahem, cíl se vypaří.

## Munice – bez dalšího vybavení
- **Phaserový článek** – vyrobitelný spotřební předmět.
- **Energie z gridu zbroje** – když nemáš phaserové články, bere si phaser energii z baterií v gridu zbroje.
  Funguje s vanilla zbrojí i s obleky z Krastoria 2 a Space Exploration.

## Výzkum
`Phasery` → `Kompresní phasery` → `Fotonová torpéda a phaserová pole`.
Se **Space Exploration** stojí celý řetězec jen **Space science pack**, takže phasery máš hned po dosažení
orbity Nauvisu. Bez SE se používají vanilla vědecké balíčky.

## Nastavení
Vše je v nastavení modu: poškození, dosah a rychlost střelby každé zbraně, poloměry výbuchů, parametry a spotřeba
věže, kapacita článku, spotřeba energie z gridu, násobitele omráčení a dezintegrace, ceny výzkumu a receptů
a styl paprsku (**TOS** modrý, **TNG** oranžový, **Voyager** červenooranžový – výchozí).
Výzkum poškození energetických zbraní posiluje i phasery.

## Multiplayer
Plně deterministické, celý stav je ve `storage`, funguje na serveru.

## Jazyky
Všech **50 jazyků** Factoria. Termíny ze Star Treku podle jazykových verzí Memory Alpha.
Překlady nedělali profesionální překladatelé – opravy jsou vítané.

### Klingonština (volitelně, pro zábavu)
Dva přepínače v nastavení přepnou názvy předmětů, technologií a režimů do **tlhIngan Hol** s názvem ve tvém
jazyce v závorce, např. `pu'HIch (Phaserová pistole typ II)`.
- *Klingonské názvy* – skutečná slovníková slova.
- *Experimentální klingonština* – autorovy vlastní, neověřené složeniny.

## Vlastní grafika a zvuky
Veškerá grafika a zvuky jsou původní a generované procedurálně. Cesty ke všem spritům, ikonám a zvukům jsou
v `config/visuals.lua`, takže je snadno vyměníš za vlastní.

---
*Star Trek is a trademark of its owner. This is an unofficial fan mod with original art and sounds.*
*License: MIT.*

*Star Trek je ochranná známka svého vlastníka. Neoficiální fanouškovský mod s původní grafikou a zvuky. Licence MIT.*
