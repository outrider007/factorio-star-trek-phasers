# Star Trek Phasery – mod pro Factorio 2.0 / 2.1

**🇬🇧 [English version](README.md)** · [Mod portál](https://mods.factorio.com/mod/star-trek-phasers) · [Časté dotazy](portal/FAQ.md#-česky)

Nastav phaser na **omráčení**, **zabití** nebo **dezintegraci**! Ruční phasery, odpalovač fotonových torpéd,
phaserový přetížený granát a phaserová věž pro Factorio 2.0 a 2.1. Dělané pro zábavu, ne pro přesný balanc,
a navržené tak, aby sedělo ke **Space Exploration** a **Krastoriu 2** (obojí volitelné).

## Zbraně
| Předmět | Poznámka |
|---|---|
| Ruční phaser typ I | malý a šikovný, režimy: omráčení / zabití |
| Phaserová pistole typ II | režimy: omráčení / zabití / dezintegrace |
| Kompresní phaserová puška typ III | velký dosah, vysoké poškození, všechny režimy |
| Odpalovač fotonových torpéd + fotonové torpédo | velký plošný zásah |
| Phaserový přetížený granát | záměrně přetížený phaser na hození |
| Phaserová věž | elektrická, bez munice, vlastní 3D renderovaný sprite |

Drž phaser a stiskni **Alt+V** pro přepnutí režimu; aktuální režim se zobrazí na obrazovce.

## Režimy
- **Omráčení** – malé poškození, zpomalí cíl.
- **Žár / zabití** – plné poškození.
- **Dezintegrace** – vysoké poškození, zasáhne i okolní nepřátele, cíl se vypaří.

## Munice – bez dalšího vybavení
- **Phaserový článek** – vyrobitelný spotřební předmět (počet výstřelů v nastavení).
- **Energie z gridu zbroje** – když nemáš phaserové články, odebere se náplň z baterií v gridu zbroje. Funguje
  s každou zbrojí s gridem (vanilla, Krastorio 2, obleky ze Space Exploration).

## Výzkum
`Phasery` → `Kompresní phasery` → `Fotonová torpéda a phaserová pole`.
Se Space Exploration stojí celý řetězec jen **Space science pack** (hned po dosažení orbity Nauvisu).
Bez SE se používají vanilla vědecké balíčky.

## Nastavení (při spuštění)
Styl paprsku (TOS modrý / TNG oranžový / Voyager červenooranžový – výchozí), násobitele ceny výzkumu a receptů,
poškození / dosah / rychlost střelby každé zbraně, poloměr výbuchu torpéda a granátu, poškození, dosah, rychlost
a spotřeba věže, kapacita článku, energie z gridu, násobitele poškození pro omráčení a dezintegraci, délka omráčení
a poloměr dezintegrace. Poškození je vždy za jeden výstřel. Výzkum poškození energetických zbraní (laser) posiluje
i phasery.

## Multiplayer
Deterministický: stav v `storage`, vše přes eventy, žádný kód jen pro klienta. Funguje na serveru.

## Jazyky
Všech 50 jazyků, které Factorio podporuje. Termíny ze Star Treku odpovídají jazykovým verzím Memory Alpha, kde
existují (např. česky „phaser“, nizozemsky „faser“, brazilsky „fêiser“, japonsky フェイザー); viz `tools/locale_terms.py`.
Překlady vznikly bez profesionálního překladatele, zvlášť u vzácnějších jazyků mohou obsahovat chyby.
Opravy jsou vítané: uprav `tools/locale_data_*.py` nebo `tools/locale_terms.py` a spusť
`python3 tools/gen_locales.py` (angličtina a čeština jsou psané ručně v `locale/en` a `locale/cs`).

### Klingonština (volitelně, pro zábavu)
Factorio klingonštinu nezná, proto jsou v nastavení modu dva přepínače:
- **Klingonské názvy (tlhIngan Hol)** – klingonské názvy zbraní, technologií a režimů ze skutečného klingonského
  slovníku (`pu'` = phaser, `pu'HIch` = phaserová pistole, `pu'beH` = phaserová puška, `pu'DaH` = phaserové baterie,
  `peng` = torpédo), s názvem ve tvém jazyce v závorce, např. `pu'HIch (Phaserová pistole typ II)`.
- **Experimentální klingonština** – funguje spolu s předchozím. Používá autorovy vlastní složeniny ze slovníkových
  slov (např. `pu'Hom` = malý phaser), které NEJSOU ověřené a mohou být gramaticky špatně.

Slovní zásoba: Klingon Pocket Dictionary od Klingonska Akademien (CC BY-SA 3.0), http://klingonska.org/dict/.
Vylepšení `locale/en/fazery-klingon.cfg` jsou vítaná.

## Úpravy vzhledu a zvuku
Veškerá grafika a zvuky jsou původní a generované procedurálně. Cesty ke všem ikonám, spritům, zvukům a barvám
paprsku jsou v `config/visuals.lua`. Generátory (nejsou v zipu modu): `tools/gen_icons.py` (ikony),
`tools/gen_fx.py` (paprsky, výbuchy, efekty), `tools/gen_tower.py` (3D model věže), `tools/gen_sounds.py` (zvuky).
Nebo stačí vyměnit PNG / OGG za soubor se stejnou mřížkou snímků.

## Vývoj
Příkazy pro kontrolu a sestavení jsou v [anglickém README](README.md#development).
Vnitřní názvy prototypů mají předponu `fazery-`.

## Kompatibilita
Factorio 2.0 (verze modu 0.6.x) a Factorio 2.1 (verze modu 0.7.x), obě ze stejného kódu; hra sama nabídne tu správnou.
Space Exploration 0.7.x a Krastorio 2 2.0.x / 2.1.x jsou volitelné závislosti.

## Poznámky ke kánonu
Režimy a vzhled phaserů vycházejí z TNG/Voyageru; odpalovač torpéd je pozemní stylizace lodní zbraně.

## Licence
MIT, viz `LICENSE`. Autor: outrider007.
Star Trek je ochranná známka svého vlastníka; jde o neoficiální fanouškovský mod s původní grafikou a zvuky.
