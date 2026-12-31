# Guide for agents

What an agent needs to work on Touring Fun without finding everything out again. The short rules are in [CLAUDE.md](../CLAUDE.md); how the larger systems work is in [DEVELOPER_NOTES.md](DEVELOPER_NOTES.md). Read the chapter for your task, not the whole file.

- [1. Reading the code cheaply](#1-reading-the-code-cheaply)
- [2. Map of the files](#2-map-of-the-files)
- [3. Coordinates, units and numbers](#3-coordinates-units-and-numbers)
- [4. A region definition, field by field](#4-a-region-definition-field-by-field)
- [5. Checklists](#5-checklists)
- [6. Running, probing and testing](#6-running-probing-and-testing)
- [7. Large jobs: subagents in worktrees](#7-large-jobs-subagents-in-worktrees)
- [8. Pitfalls seen so far](#8-pitfalls-seen-so-far)
- [9. Keeping this guide](#9-keeping-this-guide)

## 1. Reading the code cheaply

The source is about 50 files and 5,500 lines, but the lines are long: one line is often a whole function, and a file of 200 lines can be 65 kB. Reading a file whole costs 10,000 to 25,000 tokens.

- Start from the map in chapter 2 and the first comment of the file. Every file opens with a comment that says what it is for.
- Search with a window instead of printing lines: `grep -n -o -E ".{80}st\.bald.{120}" jalan-desa/src/gunung/*.js | cut -c1-260`. A plain `grep -n` prints lines of several thousand characters.
- To find every reader of a region field, search for `st\.<field>` (and `this\.st\.<field>`) across `gunung/*.js`. Chapter 4 already lists the fields.
- Files worth reading whole when you touch regions: `sites.js` (40 kB) and `terrain.js` (48 kB). Read `site.js` (65 kB), `main.js` (102 kB), `world.js` and `landmarks.js` in parts.
- Never read `kota_data.js` or `pulau.js`: they are generated data.

## 2. Map of the files

All in `jalan-desa/src/gunung/` unless a folder is given.

| Subject | Files |
|---|---|
| Start, loop, input, menus, map screen, crossings, rider and bike | `main.js` (debug object `window.__g` at its end) |
| Road and ground of everything | `terrain.js`: main road `ROUTE`, `PLACES`, height field, then the regions (`siteLine`, `prepare`, `spur`, `PORTS`, the chain of areas at the very end) |
| Region and circuit definitions | `sites.js` (`DEFS`, land formulas, helpers at the bottom) |
| Scenery of a region | `site.js` (ground, road, barriers, `forest()`, `undergrowth()`, villages, marks, sea, skyline), `rias.js` (life at the stops), `sebar.js` (rocks, jeeps, boats in large numbers), `pandang.js` (keeps landmarks in sight) |
| Landmarks | `landmarks.js` (built in code, `LANDMARKS`), `monumen.js` (loaded models), `boro.js`, `tanda.js` (name signs, gates), `toko.js` (ESPEBEU, MAMPIRMART), `pass.js`, `gerbang.js` |
| Links between areas | `harbour.js` (harbour and ferry), tunnels in `site.js`, `dunia.js` (world map: `TITIK`, `LAUT`), `pulau.js` (coastline data, generated) |
| Scenery of the main map | `world.js`, `city.js`, `lampu.js` |
| Jakarta and PIK | `kota.js`, `kota_data.js` (generated), `blok.js`, `ruko.js`, `rakit.js`, `simpang.js`, `simpul.js`, `jakarta.js`, `pik.js`, `arus.js`; land outside the height field (Pulau Golf, the mangrove): `pantai.js` (data and heights), `golf.js` (scenery) |
| Time, sky, weather, light | `waktu.js`, `langit.js`, `rain.js`, `tapak.js`, `pasca.js`, `rinci.js`, `../awan.js` |
| Traffic, people, vehicles | `traffic.js`, `people.js`, `../fleet.js` (model loading, instancing, lamps) |
| Sound | `sound.js` (engine, with the two-stroke voice for a bike with `tak: 2` and the racing exhaust; horn; `rivals()` race opponents; `lewat()` passing traffic, fed by `sekitar()` in `main.js`), `suasana.js` (sounds of the place), `musik.js` (YouTube; the player is in the page unseen, the rider sees a bar with the running title), `../audio.js` |
| Modes | `race.js`, `foto.js`, `bantu.js` (auto steer), `net.js` and `teman.js` (online) |
| Who is on the bike | `awak.js` (the kinds `pria`, `wanita`, `hijab`; options `diri`, `bonceng`, `helmB`; the look word of online mode), `wanita.js` (the woman: the seated rider and its jacket reshaped at load, the standing figure, hair and headscarf built in code), `bonceng.js` (the passenger: table `DUDUK` with one row per bike, pose rows, class `Bonceng`); fitted by `dandan`, `setDiri`, `setBonceng`, `penumpang` in `main.js`; menu rows Pengendara and Penumpang |
| Rider extras | luggage on the tail: `boks.js` (choices, menu table, top box) and `tas.js` (soft bags), option `boks`; at the sides: `samping.js` (panniers and rack), option `samping`; both fitted by `fitBox` in `main.js`. Paint colour, windshield, hand guards, extra lamps, tank bag, racing exhaust (`DUDUK`: one row per bike): `modif.js` (the choices, `cocok()` = what fits which bike, `makeMods()` builds the parts in code), option `modif` with one entry per bike, fitted by `fitMods` and coloured by `catMaterial` in `main.js`. All of these are chosen in the bike selection, `pilih.js` (tabs Warna, Modifikasi, Bagasi) |
| Graphics levels and what a picture costs | `pasca.js` (finishing), `hemat.js` (the knobs: desktop, phone, "Ultra ringan"), `tekstur.js` (smaller pictures before the upload), `rinci.js`; chosen by `ukurGrafik`, `pilihGrafik` in `main.js` |
| Loading | `muat.js` (the script of the page: loading texts, the bar, the text on the black screen; it starts `main.js`); a lost graphics context: `hilang()`, `pulihkan()` in `main.js` |
| Texts and languages | `bahasa.js` (dictionary `KAMUS` keyed by the Indonesian text, `t()`, `tulis()`, `simpul()`, `atribut()`), `tombol.js` (button prompts), `kontrol.js` (controls page `#kontrol`) |
| Phone | touch sticks, the other controls (buttons, wheel: `opt.kiri`, `opt.kanan`) and full screen at the end of `main.js`; `gyro.js` (leaning by tilting the phone, `setGyro` in `main.js`) |
| Number plates | `../plat.js` (`PLAT`: one row per bike), drawn by `pelat()` in `main.js` and as one instanced mesh in `../fleet.js` |
| Malang dan Batu | `malang.js` (all sights, plants and life at the stops) |
| Bali Timur | `balitimur.js` (Besakih, Tirta Gangga, Lempuyang, the stops, dry coast and lotus) |
| Lawu, Merbabu dan Merapi, Pangandaran, Pacitan, Ciletuh dan Pelabuhan Ratu, Suramadu | `lawu.js`, `merbabu.js`, `pangandaran.js`, `pacitan.js`, `ciletuh.js`, `suramadu.js`: one file per region with its sights, scenery and stops; the helpers of each in `sites.js` end with `_LW`, `_MB`, `_PG`, `_PC`, `_CL`, `_SM` |
| Travel book | `buku.js` (what counts, storage, the screen `#buku`); `main.js` calls `buku.temu`, `lewat`, `putar`, `jalan` and queues the news with `warta()` (notes, chapter 9) |
| Server | `server/worker.js` (online mode), `server/stats.js` and `stats_page.js` (visit statistics and the owner's page at `/touring-fun/stats`), tests `server/test.mjs` and `stats_test.mjs`; `server/README.md` has the messages and limits |
| Plain of Banten | `banten.js` (Kota Sutera, Cadas-Kukun, Grand Batavia, airport), `orang.js` (people kinds 4 and 5, made from the four models) |
| Shared building blocks | `../road.js` (`noise`, `smooth`, `lerp`, `rng`), `../props.js` (houses, poles, rails), `../veg.js` (plant cards), `../world.js` (base sky, light, materials), `kolam.js` (instance pools) |

## 3. Coordinates, units and numbers

- Metres everywhere. `+z` north, `+x` **west**. Heading 0 looks toward `+z`; the right side is `-x`.
- The road is stored as samples about 2 m apart (`DS`) in the arrays `X`, `Z`, `Y` (height), `H` (heading), `K` (curvature), `W` (half width), `ZN` (zone), `LIM` (traffic speed), `BAR` (barriers) of `terrain.js`. `s` is metres along the road (`i * DS`), `d` is metres to the right of the centre line. `pos(s, d)` gives a point; `locate(x, z)` gives `{ s, d, i }`; `elev`, `grade`, `curv`, `halfW`, `head` take `s`; `terr(x, z)` is the raw ground and `groundAt(x, z)` the ground with the road on it.
- Samples `0 .. M-1` are the main road. Every region follows in the same arrays after a gap of 2000 samples: `st.b` is its first sample, `st.n` the count. A region that gets a longer road moves the `b` of every region after it in `DEFS`.
- The main map is at `x` from -1368 to 1368. Regions and circuits lie beyond `FAR` (`x > 4000`) in cells of 3 km: centre `cx = 6500 + 3000 * column`, `cz = -4500 + 3000 * row`. `siteAt(x, z)` gives the region of a point.
- In a region definition, coordinates are `e` (east) and `n` (north) from that centre: `x = st.cx - e`, `z = st.cz + n`. `Site.en(x, z)` in `site.js` converts back.
- The ground of a region is a grid of 800 by 800 points, 3 m apart: `e` and `n` from -1198 to 1198. The rider is stopped 12 m before the edge. Existing roads stay within about ±1060; a side road needs another 170 m of room and must stay within ±1153.
- Height of a region road: the land formula on the centre line (never below 2.6), smoothed, then limited to a grade of 10 % (or the region's `curam`) and smoothed again (`terrain.js`, the loop over `SITES`). `prepare()` then cuts the road into the land with sloped banks, not cliffs. So a road never jumps by itself, but land that is rough or steep along the line gives deep cuts and high banks: shape the land for the road.
- `route` points are `[e, n, corner radius]`: straight legs joined by arcs. The arc is shortened when a leg is short (at most 48 % of it). `winding()` then adds bends of up to 6 m on the straights, less in towns, none within 170 m of the points in `near` and `lurus`.
- The built road is not the route you typed: it is smoothed and sways. A straight typed at n = 634 came out at n = 643. Before placing a fence, a landmark or a look-out by coordinates, read the built samples (`tools/offline/jalan.mjs <id>` prints every place and link with its sample).
- A `near` or `lurus` point switches the sway off within 170 m. Removing a `near` entry therefore changes that region's road; keep the point in `lurus`.
- In `land()`, a floor such as `Math.max(h, ...)` must apply only inland (shore distance above 0). Otherwise it fills the sea and the harbours find no water.
- A mark with side `'at'` has yaw 0: its local +x is west and +z is north. Town houses do not check for water; keep a shore free with `lapang(e, n)`.
- A look-out (`lihat`) needs level ground: on a slope the bike rolls away after the map jump.
- Where the land along the route is steeper than 10 %, the road is cut deep into it. Let the land follow the heights you want along the route (a few control heights in the land formula) instead of fighting the limiter.
- Zones: a sample inside a `towns` circle is `VIL` (traffic at 9 m/s, level ground beside the road, houses). `COAST`, `CITY`, `PIK` exist only on the main map.

What a side road needs (`spur()` in `terrain.js`). It is searched outward from the sample nearest to `near[<neighbour>]`:

- the road there is nearly level and straight (grade under 4.5 %, curvature under 0.012 over about 50 m) and not in a village;
- 130 m of straight ground to one side, clear of the road itself, of places, landmarks, signs, shops and lakes, with land within 13 m of the side road's height, and 130 samples away from the next side road;
- for a harbour (the link is in `PORTS` and the region has `sea: true`): the road is no higher than y = 15, the first 36 m are land, and 120 m out there is sea. A harbour in a region without sea becomes an inland bay with its own lake.

When no spot is found there is only `console.warn('no room for the road', ...)`, and the link is missing in the game.

## 4. A region definition, field by field

One entry of `DEFS` in `sites.js`. Fields marked * are needed for a road region.

| Field | Meaning |
|---|---|
| `id` * | Key used everywhere (`near`, `PORTS`, `TITIK`, saved state). The petrol station is named `ESPEBEU` plus the id with a capital. |
| `name`, `isle` * | Name on the maps; the larger place shown with it. |
| `cell` * | `[column, row]` of its 3 km cell. Used today: columns 0 to 3 in rows 0 to 5 (Sumatra has `[3, 4]` and row 5). A new row needed no change in the code. |
| `kind` * | `'road'` or `'track'` (circuit). |
| `route` * | `[e, n, corner radius]`, a closed line that must not cross itself. Circuits can use `pts` (a traced centre line) instead. |
| `land(e, n)` * | Height of the natural ground. Helpers: `bump`, `n2` (noise), `smooth`, `terrace`, `cone`, `gunung`, `coast(dc)`, `caldera`, `karst`. |
| `near` | `{ neighbour id: [e, n] }`: where the side road to that neighbour should start. |
| `curam` | `(e, n) => grade`: the steepest grade of the road there, for a real climb that is steeper than the usual 10 % (Sitinjau Lauik: up to 0.2 round the hairpin). Give 0.1 everywhere else. |
| `jangkau` | `{ neighbour id: samples }`: the side road starts no further than so many road samples (2 m each) from its `near` point. Without it `spur()` takes the cheapest spot within reach, which can be a new stretch hundreds of metres away. |
| `cabang` | `{ neighbour id: [e, n] }`: the same for a link that is added to a finished region. Unlike a `near` point it does not stop the sway of the road, so the region's road stays as it was. |
| `titian(e, n)` | Height of the road where it is on a bridge, `null` elsewhere. The road keeps that height and `prepare()` leaves the land below alone (sea, a river). The deck, piers and rails are built by the region's own file. |
| `gate` * | `[e, n]`: default start of the search for side roads without a `near` entry. |
| `lurus` | Points where the road gets no extra bends. |
| `sea`, `shore`, `laut` | `sea: true` draws the sea at y = 0. `shore` is your own function used by `land`: `isle(polygon, wobble)` gives metres inland from a coast polygon. `laut` moves the sea plane further out. The horizon and the minimap assume sea in the south; `utara: true` says there is open sea in the north as well, `lautN: 1` that the sea is in the north instead, `lautB: 1` that it is in the north and the west (`aceh`: no far mountains in the west, uniform `uBar` in `world.js`), `keliling: true` that it is an island with sea on every side (`sabang`). |
| `towns` * | `[e, n, radius, text of the welcome gate]`: villages. The text is optional. |
| `city` | `[e, n, radius]`: the one town with street blocks (`urban()` in `site.js`). `lapang(e, n)` keeps a lawn free in it. |
| `houses` * | Style: `sunda`, `jawa`, `tengger`, `bali`, `sasak`. |
| `pulau` | Island group of the region on the map screen: `'sumatera'`, or left out for Jawa, Bali, Lombok (`PULAU` in `main.js`). |
| `rumah`, `gerbang` | `rumah: '<name>'`: a house style drawn by the region's own file. The file registers `GAYA.<name> = (props, w, l, options) => true or false` (`GAYA` from `props.js`); `false` leaves that house an ordinary one of the `houses` style. `town()` in `site.js` switches it on while it builds the villages, and `GAYA.st` is the region. Examples: `bolon` in `toba.js`, `gadang` in `sumbar.js`. `gerbang: 'polos'`: plain plastered pillars for the welcome gates of the villages, in place of the temple-stone towers of Java and Bali (`gapura()` in `tanda.js`). |
| `trees` * | Kinds picked at random: `wide1`, `wide2`, `wide3`, `slim`, `palm1`, `palm2`, `banana`, `bush`. Near a coast palms take over. |
| `bald(e, n)` | 0 to 1: share of trees left out (open ground, views). `pandang([...])` builds one for look-outs. `sparse` thins the whole region. |
| `hutan(e, n)` | 0 to 1: forest. Dense tall trees close to both sides of the road with crowns over it, thick undergrowth, a dark forest floor, a yellow centre line with leaf shade on the road, black-and-yellow posts on bends. Above 0.3 it switches `rice`, `tea` and `farm` off; no stalls or village props stand in it. Shown dark green on the area map. |
| `rice`, `tea`, `farm` | `(e, n) => 0 or 1`: fields. Their borders are bent by noise at the end of `sites.js`, so they do not follow your lines exactly. `undak: true` keeps the banks of rice terraces in grass. |
| `sabana`, `ash`, `wall` | 0 to 1: dry grass, volcanic sand (rideable, no trees), bare rock. `sabana` alone gives the tall straw and scattered trees of Bekol; together with `ash` it is the short dry grass of Bromo. A region with `ash` must also define `sabana` and `wall`. |
| `petak(e, n, m)`, `kecil(e, n)` | `petak`: a plot where nothing grows or stands (the power station). `kecil`: 0 to 1, smaller bluish trees on the slopes of a big mountain. |
| `datar`, `kali(e, n)` | `datar: [[e0, e1, n0, n1]]`: land levelled to just below `DATAR` (8 m) after the road is cut in. `kali`: metres from the water of a canal; `prepare()` digs its bed, also under the road (a bridge has to be drawn there). The water is drawn by the region itself (`banten.js`). `dasar: y` sets the height of the bed (default `DATAR - 2.7`); `dasar: -2.6` with `datar: []` gives a river at sea level whose water is the sea plane (`pangandaran`). |
| `lantai` | `[[e0, e1, n0, n1, kind]]`: paved ground beside the road that can be ridden onto without a step (streets of an estate, car parks). Only on `datar` land. `lantai()` in `terrain.js` gives the distance, `groundAt()` its height, `paved()` counts it as road; barriers and bend signs are left out where it meets the road. |
| `beton(e, n)`, `tanah(e, n)`, `rumput` | `beton` 0 to 1: concrete road (only in a region that also has `hutan`, the shader variant is shared). `tanah` 0 to 1: bare red earth on slopes. `rumput`: brightness of the grass tufts on open ground (default 1.1). |
| `lakes` | `[e, n, radius, colour]`. The basin is dug by `prepare()`. |
| `danau` | `true`: the land below y = 0 is a lake of any shape that the region draws itself (one plane with `site.waterMat(colour, null)`), without `sea`. The area map then paints it as water (`toba`). |
| `gunung`, `cones` | `gunung: [[e, n, radius]]` marks real peaks of the land for the ground shader. `cones` are the far mountains painted on the horizon (`skyline()` in `site.js`). |
| `vents`, `smoke` | Bare ground around a vent; a plume `[e, n, height, size]`. |
| `tone`, `sand`, `batu` | Colour factors of ground, sand and rock. |
| `places` * | `[id, name, note, [e, n], side, lay-by radius, view]`. The place snaps to the nearest road sample. Side: `'n' 's' 'e' 'w'` (compass side of the road) or `1` / `-1` (right / left). Radius 0 means a place on the road without a lay-by. View 1: a look-out. View 2: no stock stalls. View 3: no stock people and vehicles either, the region's own `HENTI_<REGION>.<id>` puts everything there. Place ids must stay stable: the map and saved state use them. |
| `lihat` | `[place id, landmark kind or null, a, b, target a, target b]`: where a map jump puts the rider and what it faces. With a landmark kind the numbers are metres right and forward of the landmark; with `null` they are `e, n`. |
| `marks` | `[kind, [e, n], side, offset from the road, radius of level ground]`: landmarks from `LANDMARKS`. Side `'at'` puts it exactly at `[e, n, height]`. |
| `shops` | `['spbu' or 'mart', [e, n], side]`. |
| `signs` | `[text, [e, n], side, shift in samples, { style, pad, col, off }]`: standing letters. |
| `jalan` | `[street name, [e, n], 1 or -1]`: road-name signs. |
| `belah` | `[[n from, n to]]` (banten): the route road there is 8 m wide each side with a median in its middle (`MED`, `MED_W` in `terrain.js`). Traffic, collisions and auto steer respect it without more code. `punggung()` lifts the wide road's edges to the paved ground beside it. |
| `ayun` | `[scale, start, points, from, shift]`: holds the sway of the road still when the route before it gets shorter or longer. Without it a change in the plain moves every bend in the mountains by metres. `from` and `shift` are for a stretch that grew in the middle of the route: beyond `from` metres along the line the sway is read `shift` metres further (a negative number for a route that got longer). |
| `petak` | Called with a margin: above 2 it means no houses and bushes, below that no grass either. |
| `bentar`, `penjor` | Bali: split gates across the road at these points; bamboo poles in villages. |
| Circuits | `len`, `hw` (half width), `bias`, `start`, `pit`, `pitSide`, `plain`, `roof`, `seaN`, `note`. |

`next` is written in every entry but no code reads it: the order of the areas is the list at the end of `terrain.js`.

## 5. Checklists

### Changing the road or land of a region

1. Save the road check first (chapter 6): `node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs > .work/cek/before.txt`.
2. Edit `route`, `land` and the fields that carry coordinates: `near`, `gate`, `towns`, `places`, `lihat`, `marks`, `shops`, `signs`, `jalan`, `lakes`, `bald`, `rice`. Look for constants at the bottom of `sites.js` that follow the old road (for example `ULUN`, `KIDUL`, `LIHAT`).
3. Run the road check again, and once with your region's id. Only your region may have a new hash; its `grade` must not exceed 0.1 (unless the region sets `curam`) and `low` must stay above 2; its `links` must list every neighbour; no `no room for the road`; the closest two parts of the road stay well over 26 m apart. Draw the map with `tools/offline/peta.py`.
4. Look at it in the game with `tools/banyak.py`: a rider view at every place and look-out, each harbour or tunnel, the forest and field stretches, one top view of the whole region, day and night.
5. Nothing may stand in the road or in the sea: villages, signs, shops, landmarks.
6. The check in `tools/kota_cek.py` compares region roads with `tools/kota_utama.json`. After an intended change the main session makes a fresh dump (`python tools/kota_dump.py --port <port> --out .work/cek/utama.json`), runs `python tools/kota_cek.py --data jalan-desa/src/gunung/kota_data.js --utama .work/cek/utama.json` (only the last rule may fail, with `['other regions']`), and then copies only the value of `all` into `tools/kota_utama.json`. That file is also the input of the city generator, so its other values stay as they are.

### Adding a region

1. `sites.js`: append the entry at the **end** of `DEFS` (existing regions then keep their sample numbers) with a free `cell`.
2. `terrain.js`, last lines: for a tunnel to a region that exists, add both directions as pairs to the list of the last loop ("The six regions that complete Java"); a pair is skipped while one of its regions is not in `DEFS`. The older ways still work: the chain `C`, or an extra pair and a `spur(null, 'puncak', ...)` line for the main map. Add harbours to `PORTS` in both directions.
3. Neighbours: add a `cabang.<new id>` point in their definitions, not a `near` point (that would change the neighbour's road). The road check must then show the neighbour with the same hash and one more link; if it prints `no room for the road`, try another point (a level, straight stretch outside a village with 130 m of free land to one side).
4. `dunia.js`: a `TITIK` entry `[longitude, latitude, label x, label y, align, badge offset]` and, for a ferry, a `LAUT` entry keyed by the two ids in alphabetical order (the points of its sea lane and where the ship is drawn). A region without a `TITIK` entry stops the game from loading (`main.js` sorts the areas by it); a `TITIK` id that is not in `DEFS` is left out. Then run the map test (chapter 6, `tools/cek_dunia.js`): it must report no problems, and look at its picture.
5. Tables keyed by region id: `rias.js` (`REGION` and `stop`; without a `REGION` entry `rias()` returns early), `toko.js` (`LOCAL`), `suasana.js` (`WOODS`, `BUSY`), the ship name in `harbour.js`. Search for `'bromo'` to find others.
6. `main.js`: colours of the area map (`siteMap`), sea side of the minimap. `index.html`: the areas are chosen in two steps: the island group (`#pulau`, the list `PULAU` in `main.js`: Sumatera; Jawa, Bali, Lombok) and then the area (`#isle`, six columns, only the buttons of the group on show). A region belongs to the group named by `pulau` in its entry (`pulau: 'sumatera'`; without it Jawa, Bali, Lombok). The row of groups and three rows of areas are all that fits at 1280 x 720, so a group holds 18 areas at most; a third group is one more entry in `PULAU`. Do not make the world map narrower than `338px`: the rows with two buttons then wrap and the column grows instead of shrinking. With a gamepad the areas are a grid (left and right in order, up and down by row, up from the first row to the groups, down from the last row or A into the places); test it with `tools/cek_peta.js` (chapter 6). Measure the lowest button of the map screen at 1280 x 720 afterwards (it must end above the panel's lower edge, 680). A long name gets `short` in its entry for the button.
7. New landmark kinds go into `LANDMARKS` in `landmarks.js`. A `marks` kind without an entry there stops the game from loading. Larger sets can live in a file of their own, as `paiton.js`, `tapal.js` and `banten.js` do.
8. Texts: `README.md` and `DEVELOPER_NOTES.md` name the regions and their number; the table `AREAS` in `server/stats_page.js` names them for the statistics page. The travel book counts the new places, links and the region by itself. Its left page holds one rule per area: 24 areas fit without scrolling on a screen 700 px high with `--r:23px` (`fit` in `tools/cek_buku.js`), with no room to spare: a 25th needs another change (a second column, or a lower cover).
9. Run the checklist above, then jump to every place and ride every link in both directions: `python tools/shot.py --port 8101 --path "/?daerah=<id>&tautan=<id>-<neighbour>" --js @tools/cek_daerah.js --load 90` reports `ok` or what went wrong for each.
10. Test the lanes and ride the loop: `--path "/?d=<id>" --js @tools/cek_halang.js` must report `"hits": 0` (nothing solid in a lane at road height), and `--path "/?d=<id>" --js @tools/cek_putaran.js`, then again with `&balik=1`, must come back with empty `air`, `down` and `still` (one lap with auto steer each way, about two minutes each). Numbers from the offline road check do not show a pier or rail in the road.

### Adding a landmark built in code

Read the comment at the top of `landmarks.js`: a builder returns `{ g, solid, people }` and looks toward `+z`. Add it to `LANDMARKS`, place it with `marks` and give it a `lihat` row. Light at night comes from emissive colour or points, never from a new light: the uniform `night.value` drives lit windows, and a street lamp is an item `{ type: 'pju', ... }` pushed to `site.items`. Check it from the road by day and with `--weather malam`, and compare `frame ms` with a place nearby.

### Adding a downloaded model

Only with a free licence, after reading its Sketchfab page. Convert vehicles with `tools/kendaraan.py`; every vehicle needs its `_WHEEL` attribute or the wheels stand still. Add the link to `jalan-desa/CREDITS.md`. Raw downloads stay in `downloads/`, which git ignores.

Looking for a model:
- Sketchfab answers without a login: `https://api.sketchfab.com/v3/search?type=models&downloadable=true&categories=cars-vehicles&q=<word>` (24 a page, follow `next`; without the category a word like `wave` drowns in other things), `.../v3/models/<uid>` (description, licence label, tags, uploader), `.../v3/models?user=<name>` (what else the uploader has) and `.../v3/comments?model=<uid>`. Read all four: a tag (`gta`, `mod`, `createdwithai`) or the uploader's other models often say what the description does not.
- `python tools/lihat_sf.py --port 8101 --out D:/touring-fun/.work/shots <name>=<uid> [--kawat]` shows a model from six sides and lists its parts, materials and pictures, before anything is downloaded. One `Geometry` means a model in one piece: its wheels are not parts of their own.
- A request to an outside site carries a plain browser name as its client, never this project's name.
- Elsewhere (looked at on 2026-12-29 for an underbone of the Honda Wave kind): packs on itch.io mostly allow use in a game but not passing on the files, which a public repository does; CGTrader, TurboSquid, Hum3D and Free3D have no free licence; Printables (`https://api.printables.com/graphql/`, no login) has spare parts, not bikes; Blend Swap, OpenGameArt and Poly Pizza had no underbone. No hand-made one with a free licence was found anywhere: `revo` is an AI-made model (its page says so) and `mxking` a sport underbone.

### Adding a bike

Everything about bikes in one place: the order of work, every entry a bike needs, and what cost time in the bike jobs of December 2026. The sections of chapter 8 named here hold the details; read those for your case, not all of them.

Ask the user first, all at once: which year or variant, the name (made up but familiar, never the official model name, `CLAUDE.md`; propose one and say which real bike it is), the kind it is listed under, the colours, and whether they have photographs or you find them.

Where the model comes from
1. Search Sketchfab once ("Adding a downloaded model" below). Not usable: "Standard" and "Free Standard" licences, NC licences, scans, AI-made models with one `Geometry` and `texture_pbr_*` pictures (unless the user accepts one, as for `revo`), two uploads with the same triangle count, uploaders whose other models are cars of known games. Searched without a usable result, do not repeat: underbones of the Wave, Supra and Vega kind (2026-12-29), ZX-6R (2026-12-30), R 1250 GS, Omo X, Ninja 150 R and RR, Forza, XMAX and CB150X (2026-12-31; the CB500X found there is another bike), Win 100, Astrea Grand, Aerox 155 and R25 (2026-12-31; the one Aerox there is a drag-modified upload of unknown origin, and an R25 was dropped because its body is that of `r3`).
2. A usable download is converted with `tools/kendaraan.py` (`xadv`, `revo`, `mxking` are the examples with a `susun` function).
3. Otherwise the bike is built in code from photographs, with small parts taken whole from a bike the game already has. Bases so far: `naked` (levers, switches, grips, sprocket, caliper, tank cap) for `xsr`, `cbr`, `zx6r`, `ninjar`, `ninjarr`; `mxking` for `satria`; `vino` (engine, belt case, shock, stand, controls) for `mio`; `xadv` through `tools/srgt_donor.npz` (grips, switches, levers, fluid cups) for `srgt`, `xmax`, `gs` and `cb150x`; `pcx` for `forza`; `ola` for `omo`; `srgt_donor.npz` also for `aerok`; the grips of `mxking` for `grand`; `win` and `es2` take nothing. The mechanical parts of `nmax` are too coarse to reuse (their detail is only in the picture). The donor is named in `CREDITS.md`.

Building from photographs, in this order
1. Photographs: right side square-on, front three-quarter, rear three-quarter; left, front, rear and cockpit if they exist. Wikimedia Commons first, then a dealer's walkaround set or sales listings, image search only in a real browser. They go to `.work/foto-<key>` and never into the game.
2. Dimensions from the data sheet. Scale the side photo from the hubs and the tyre radius, correct for perspective, fit the cameras of all slanted photos together (CBR and Satria sections).
3. `tools/<key>.py`, importing the blocks of `xsr.py` (and `cbr.py`, `srgt.py`, `zx6r.py`, `satria.py`, `mio.py`). Nearest example: `xsr.py` naked, `cbr.py` and `zx6r.py` faired with a livery, `srgt.py` scooter with folded panels and a clear screen, `mio.py` scooter on a donor's mechanics, `es2.py` all in code.
4. Shape work in the numpy z-buffer preview (2 s a picture) from the fitted cameras of the photographs, compared with them on one sheet. The browser comes last. Type outlines as pixels of the side photograph plus a width; solve corners of panels from two or three views.
5. In the first round, because the user asked for each of them after seeing a bike without: flat faces with narrow bevels and fold lines (not rounded; but shade folds below about 35 degrees as one curve, or the bike looks cut from stone: `lembut` in `xmax.py`), wear (dust, rubbed edges, uneven gloss), mirrors, a readable dial, lamps with depth. No maker's name, badge or model lettering. A livery is drawn anew, without words.
6. `tools/cat/<key>.json`, then `python -P tools/cat_motor.py <key>` after every run of the builder.
7. The rider: `python -P tools/lengan.py <bike of the same posture> <key> ...` writes `rl_<key>.glb` (the rider; a player's bike itself has one level and no far model) and `jk_balap_<key>.bin`; delete `jk_coklat_<key>.bin`, `jk_kulit_<key>.bin` and `r_<key>.glb`.

Entries a bike needs. A missing one gives no error, only the fault named in brackets.
- `main.js`: a row in `BIKES` (fields: comment above and below the table; `tak: 2` and the fields of `rxk` for a two-stroke), `HEAD` (no headlamp glow at the right height).
- `siluet.js`: the key in the list of its kind in `JENIS` (the bike is not in the selection: `URUT` is made from these lists).
- `bahasa.js`: the English text of the `note`, keyed by the Indonesian note letter for letter (the English game shows the Indonesian note).
- `modif.js`: a row in `DUDUK` with `potong` (no Knalpot row in the Modifikasi tab), a row in `KOREKSI` (`tank` for a bike with a tank, `tembak` for a scooter), `KACA_ASLI` for a clear screen of its own, `cocok()` for parts that do not fit.
- `bonceng.js`: a row in `DUDUK` with `helm` (the menu says "Motor ini tanpa jok penumpang"; without `helm` the helmets can meet).
- `samping.js`: `SISI` (side cases). `jalan-desa/src/plat.js`: `PLAT` and `DEPAN` (number plates).
- `server/stats_page.js`: the name in `var BIKES` (the statistics page shows the key). One long line: the main session edits it.
- `jalan-desa/assets/models`: `p_<key>.glb`, `p_<key>.jpg`, `rl_<key>.glb`, `jk_balap_<key>.bin`. No entry in `sw.js`.
- `jalan-desa/CREDITS.md`: a row that says what came from which model and what was built in code.
- This guide: the rebuild commands with their numbers, in a section of chapter 8.

Numbers
- `top` is m/s, `acc` m/s² at a standstill (`a = acc * (1 - (v / top)²)`); the opponents of a race take both from the player's bike. Set them from the real bike's class against the table, not from its data sheet: 100 cc commuter 26.5 / 4.1, 100 cc underbone 25.5 / 3.9, 125 cc commuter 30 / 4.7, 155 cc sport scooter 33.5 / 5.3, 155 cc sport 41 / 7.0, 250 cc scooter 37 / 5.2, 300 cc twin 46 / 7.8, 745 cc scooter 42.5 / 6.9, 900 cc triple 52 / 9.2, 636 cc four 56 / 9.4.
- `maxLean` from the model: the smallest y / |x| over the parts that are not wheels, then arctan, a little below it.
- `tail` is the height and z of the tail lamp's glow, `rak` the place of the soft bag when the lamp is far behind the seat, `tunduk` the look down in first person (set it with the rider visible).

Checks, all in one browser session where possible
- Comparison sheets, photograph left and game right, from the photographs' viewpoints.
- `tools/cek_modif.js`: the bike alone from all sides; `warna=kuning`; top box, side cases, tank bag, soft bag; `bonceng=pria` with its views; `knalpot=racing` with the `pipa` views; `condong=maks`; `pandang=mata` alone, and with `tuck=1`; by night.
- `tools/cek_pilih.js` with `jeda=2500`: the bike under its kind, with keyboard and gamepad, at 740 x 360 and 390 x 780.
- `frame ms` against a bike of the same kind in the same probe.

What cost time before (do not repeat)
- Shaping in the browser. Each look costs a minute and a browser place; the numpy preview costs 2 s.
- Judging wear in the numpy preview: it shows wear far stronger than the game. Shape in the preview, wear in the game.
- Cutting a donor part out by a box in space (black splinters in first person): take parts whole by `komp`.
- Round panels and wide bevels, then a second round after the user's "too smooth, too round".
- Running a builder with `--help`, `--potong` or `--daftar` and forgetting `cat_motor.py` afterwards: every run rewrites the model without paint marks.
- `potong` points left from before a rebuild: they work by position, make them anew.
- `--up` and `--back` of `lengan.py` also move hands and feet: subtract them in `--hand` and `--foot`.
- Many single `shot.py` runs with other agents at work: loads time out. One session, many views.
- A table entry found missing only by the user: go through the list above before reporting.
- A brief that called `rl_<key>.glb` a far level and left out `bahasa.js` (2026-12-31): briefs for bike agents point at this section instead of listing the entries again.
- At the merge: two agents adding to the same list line (`JENIS`, `var BIKES`) are placed by hand; lines an agent added with bare LF; `tools/gabung_daerah.py <name> <flat base folder>` does the rest.
- Camera fits that ran for minutes: fit all photographs together with a sparse Jacobian, a fixed image centre, a cap on the evaluations and two known lengths across the bike; leave bars and screen out. Then it takes seconds and the first build matches.
- Stale choices in `cek_modif.js` (luggage and passenger stay stored within a browser session), and one-line shell commands with nested quotes. Both are in "Found while adding six bikes and the electric voice".

Makers' names in a model's picture (since 2026-12-31)
- A model's picture must hold no maker's name, logo, model lettering, tyre, parts or clothing brand, sponsor, shop or web address. Scan the picture of every new model before it goes in: whole, then in parts (`python -P tools/hapus_merek.py kisi <picture> out.png x0 y0 x1 y1`), dark tiles brightened three to five times (tyre lettering is black on black). Atlases hold lettering mirrored and upside down.
- Paint over with `python -P tools/hapus_merek.py tambah <picture> x0 y0 x1 y1 "<what was there, without the name>"`. Each patch is kept in `tools/merek/<picture>.json`, and **`python -P tools/hapus_merek.py` is run again after every builder or converter run** (`tools/<key>.py`, `kendaraan.py`, `jaket_kaki.py`): they write the picture anew. A plain run that prints nothing means every patch is in.
- Only the pictures are scanned. Lettering that is modelled is left alone (the user, 2026-12-31: too much effort); the three cases that were already fixed stay (`p_r15`, `p_r3`, `p_pcx`, tables `tools/merek/*.glb.json`), and after a new conversion of one of those three the plain run puts them back.

## 6. Running, probing and testing

    node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs            # all roads, no browser, a few seconds
    node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs bali       # one region in detail
    python tools/offline/peta.py bali                                         # its map: .work/offline/bali/peta.png
    python tools/devserve.py --port 8101 --root .
    python tools/banyak.py --port 8101 --out .work/shots --sheet lembar a=@bekol b=bali:-620,520 sky=malam c=@paiton d=top:bali:0,0,2700
    python tools/shot.py --port 8101 --place tanahlot --weather cerah --out .work/shots/tanahlot.png
    python tools/shot.py --port 8101 --place pasir --top 600 --out .work/shots/top.png
    python tools/shot.py --port 8101 --js @tools/cek_jalan.js

- `tools/offline/jalan.mjs` runs `terrain.js` in node with a small stand-in for three.js. It prints the same table as `cek_jalan.js` (the hashes are identical to the browser's) and, for one region, length, height range, tightest radius, deepest cut and fill, the closest approach of the road to itself, and every place and link with its sample. `peta.py` draws relief, fields, road, places, landmarks and links from its data. Use these while shaping a region; open the game when the numbers are right.
- `banyak.py` takes many pictures in one browser session and joins them into one sheet: `name=@place`, `name=area:e,n[,rev]`, `name=top:area:e,n,h`, `sky=malam`. One sheet of nine pictures is one image to look at.
- `banyak.py` also takes `name=lihat:area:e,n[,m[,deg]]`: a look at the point itself from m metres at eye height, from the side of the road. Use it for anything that stands beside the road; the rider views look along the road and miss it.
- `cek_parkir.js` measures every parked vehicle of every area against the surface drawn below it (a ray from above, with the rider moved next to each group). Run it after a change to pavements, kerbs, slabs or to the code that parks vehicles. On 2026-12-26 it listed 35 of 2,844 vehicles on the main map and about 30 per region, nearly all of them slopes of 0.1 m along the vehicle.
- Sheets of the player's bikes: `python tools/shot.py --port 8101 --place kelok --w 1920 --h 1080 --path "/?motor=r3,cub,nmax&warna=merah&kaca=bening&pandang=kiri,serong,kokpit" --js @tools/cek_modif.js` (one row per bike, six at most; one bike alone gets a grid of views; the parameters are at the top of the probe).
- `shot.py` loads the game in headless Brave, starts a ride, jumps to a place, waits, runs `--js`, prints `frame ms` and console errors, and saves a picture. It needs a running server. The first visit to a region builds it and takes some seconds. One console error `404` is there on an unchanged local copy too.
- `--place` takes a place id. Ids: `--js "return __g.PLACES.map(p => p.id)"`. Weather: `cerah`, `malam` and the others in the menu.
- `--js` is the body of an async function with `__g` in scope. `__g` holds among others `PLACES`, `SITES`, `SPURS`, `P` (the rider: `x`, `y`, `z`, `v`), `teleport(s, name, free)`, `cross`, `world`, `waktu`, `scene`, `camera`, `renderer`, `opt`. Everything else can be imported in the probe, and is the same module the game uses: `const T = await import('/jalan-desa/src/gunung/terrain.js')` gives `X`, `Z`, `Y`, `K`, `W`, `DS`, `M`, `SITES`, `terr`, `groundAt`, `locate`.
- `tools/cek_jalan.js` prints for every area a hash of its road, the number of samples, the length, the steepest grade, the lowest point and its links. A baseline of the unchanged game is cheap to make; make it before the first edit.
- Useful calls: `__g.teleport(T.nearestAny(st.cx - e, st.cz + n).i * T.DS, 'x')` jumps to a point given in region metres; `__g.put(s, true)` turns the rider round; `__g.openMap()` opens the map screen; `__g.cross('<neighbour id>', L)` makes a crossing over the side road `L` (an entry of `T.SPURS`). `T.locate(x, z)` is null away from the road, `T.nearestAny(x, z).i` always finds a sample.
- Whole laps without waiting: `__g.G.manual = true`, then call `__g.step(1 / 60)` in a loop. Five laps take about a minute. Test with traffic off first: with traffic a bot that never brakes hits vehicles, which looks like a road fault and is not one.
- `frame ms` from `shot.py` cannot go below about 16.6 (the screen rate), so it hides small differences. To compare two versions, force the graphics card to finish each picture (`gl.readPixels` of one pixel after the draw) and measure both under the same load. Repeats at one spot differ by up to 7 ms.
- A mistake in a module (a duplicate name, a missing export) shows only as a load timeout. Run `node --check <file>` after an edit, pass `--load 60`, and read the `pageerror` line.
- To compare the cost of two places, time `__g.draw(0)` followed by `gl.finish()` over 150 pictures; `frame ms` is tied to the screen.
- Source files have CRLF line endings. A multi-line text replacement in Python fails unless the file is opened with `newline=''` and the pattern has the same endings.
- A crossing probe: put the rider 40 m into the side road with `v = 9` and the heading of the side road, then wait until `T.siteAt(P.x, P.z).id` is the neighbour. A ferry needs more than 8 seconds for its screen.
- A command that runs longer than about three minutes is moved to the background, and piped Python output stays in its buffer: use `python -u` and write to a file.
- Time and weather in a probe: `__g.waktu.set(17.5)`, `__g.waktu.rain(1, true)` (notes, chapter 4).
- Pictures of the bike itself: set `__g.G.manual = true`, then `P.lean`, `P.foot`, `P.v`, wrap `__g.renderer.render` to place the camera relative to `P` (as `LOOK` in `banyak.py` does; `draw()` sets the camera anew each time) and call `__g.draw(0.0001)`. `__g.setBike(k)` is async; `__g.bikeRoot.children[0]` is the bike and the rest its luggage. A gamepad is simulated by replacing `navigator.getGamepads` and pressing buttons 12 to 15 and 0 for about 0.1 s each.
- Run one headless browser at a time per agent, and at most three on the machine: with four, loads time out for no real reason.
- Temp files go to `.work/tmp` on drive D: (`shot.py` does that itself). For other scripts set `TEMP` and `TMP` there.
- Look at every picture you save. A probe that returns numbers is not a check of how it looks.
- A landmark from all round and from above: `python tools/shot.py --port 8101 --path "/?daerah=sabang&tempat=kilometernol&benda=tugunolsg" --w 1920 --h 1080 --js @tools/cek_keliling.js --load 90` puts six views on one sheet (`benda` is the kind of the spot or `e,n`; `pandang` sets your own views; `jauh=<place>` shows the far level). Do this for every landmark built after a photograph: the pictures from the road show one side only.
- The travel book: `python tools/shot.py --port 8101 --path "/?daerah=jogja" --js @tools/cek_buku.js --load 90` (`&en=1`, `&pad=1`, `&nama=...`, `--w`, `--h`). `rows` and `clipped` must be empty. Inside the two pages every vertical padding and margin is 0 or a whole `--r`, or the writing leaves the rules. Printed words (label, slips, stamp) keep the font of the game; only what the rider would write is in Caveat.
- A font is shipped in `jalan-desa/assets/font` with its licence beside it and a line in `CREDITS.md`, and loaded with `@font-face` from there, not from a font service: the game must work offline. The Latin part of a Google font comes as one `woff2` from the address in its `css2` stylesheet.
- Photo mode: `python tools/shot.py --port 8101 --path "/?x=1" --place malioboro --w 1920 --h 1080 --js @tools/cek_foto.js --load 90` shows the own bike with the lamps on and off, by night and by day; the strength of the headlamp light must be 0 when off and `padam` false after leaving.
- The map screen: `python tools/shot.py --port 8101 --path "/?x=1" --js @tools/cek_peta.js --load 90` measures the right column at the size of the window (`--w`, `--h`) and walks the island groups and area buttons with a stand-in gamepad. `lowest` must stay below `panel`, `clipped` and `missed` empty. On screens lower than 560 px the buttons beside the list scroll by design, so `lowest` is larger than the window there.
- The world map: `python tools/shot.py --port 8101 --path "/?lihat=lawu" --js @tools/cek_dunia.js --load 90 --out .work/shots/dunia.png` draws the map for every area as "here" in both languages and reports labels, dots, circuit badges, ships, leader lines, sea names and "Kamu di sini" that touch each other; the picture shows the map for `lihat` (`&sel=<id>` selects another area, `&geser=x,y` moves the crop). To lay out labels without a browser, draw them with PIL and the real font (Barlow Condensed 700, 34 px on a 1560 px wide canvas): text widths from another font are wrong by a quarter.
- A `//` comment added in the middle of a long line removes the rest of that line: in a source file the code after it is gone without an error, in a `--js` probe the result is "Unexpected end of input". Use `/* */`. `node --check` does not accept a probe file (it has a top-level `return`); test it with `new (Object.getPrototypeOf(async function () {}).constructor)(text)`.
- `sed -i` in Git Bash writes LF line endings into a CRLF file. Edit with the Edit tool, or with Python and `newline=''`.
- Cost of several places on a quiet machine: a probe that jumps to each place in turns for four rounds, draws 70 pictures with `__g.G.manual = true`, `__g.draw(0)` and `gl.readPixels` of one pixel, and returns the lowest and the middle value with `renderer.info.render.calls`. Set `__g.opt.cars = 0` first.

## 7. Large jobs: subagents in worktrees

The user wants big build work done by subagents (model `opus`), planned and merged by the main session. What worked:

1. Decide the split so that each agent owns whole files or whole entries. Write down the names both sides must agree on before they start (ids, field names, keys), and who owns each shared change.
2. One git worktree and branch per agent, inside the ignored folder: `git worktree add .work/wt-<name> -b <name>`. All game files are tracked, so a worktree runs by itself: `python tools/devserve.py --port <own port> --root .work/wt-<name>`.
3. Save the road check of the unchanged game once (`.work/cek/`), for the merge.
4. The brief for each agent contains: the user's request in their own words and the paths of their pictures; the goal in order of priority; which files to read first (this guide, chapters by number); what the agent owns and what it must not touch; the names agreed with the other agents; the rules of `CLAUDE.md` that apply; its worktree, port and temp folder; what to check and how; and what the final report must contain (files changed, existing lines edited in shared files, numbers measured, pictures, open points, and what it had to find out the hard way).
5. Because lines are long, two agents that edit the same line always conflict. Ask them to add new lines or functions in shared files instead of editing inside existing lines, and to list every existing line they changed.
6. Agents do not commit, push or deploy. The main session merges: the first agent's work with `git diff > x.patch` in its worktree and `git apply x.patch` in the main folder; the next ones file by file. A file only they changed is copied. A file both changed is merged with `python tools/gabung.py <file> <base> <their file>`, which merges long lines word by word; take the base with `git cat-file --filters HEAD:<path>`. Then `node --check` every file, the road check against the baseline, the crossings between the areas that were touched, and the pictures again in the merged copy. Only then report to the user.
   For region agents that only add lines, `python tools/gabung_daerah.py <name> [folder with the base files]` does the merge of `.work/wt-<name>`: new files are copied, and every block of lines the agent inserted is put before the base line that followed it, so that it lands after what earlier merges put at the same spot. It lists what it could not place (a changed line, an anchor that is not unique: the helper block above `DEFS` in `sites.js` is one) for merging by hand.
   A second batch starts from the merged state, which is not committed: make the worktree, apply `git diff HEAD --binary` of the main folder in it, copy the untracked files, and keep copies of the shared files as the base for its merges (`.work/cek/<job>/base2/`).
   Leave a shared file out of the base folder when the main session rewrites it during the job (`dunia.js` in the Sumatra job): the tool then skips the agents' lines in it. Two agents that each need the same new hook (a house style, an export line) each build their own: say in the brief who builds it, or join them at the merge.
7. Ask every agent to end its report with what a guide would have saved it, and put that into this file.
8. Give every agent its own port and its own temp folder, and tell it to check that the port is free first: on Windows two servers can listen on one port without an error, and the other agent is then served the wrong files. A server is stopped by the process id noted when it was started, never by a search for the port or the program name.
9. Tell the agents not to edit this guide; their notes come in their reports and the main session writes them in at the merge. Otherwise every merge conflicts here.

Small one-file fixes do not need any of this.

## 8. Pitfalls seen so far

- A shared index helper once broke the main road without any error. Hence the road check after every change to `terrain.js`.
- Side roads and harbours are placed by search. After land or road changes they can move or vanish with only a console warning.
- `kota_buat.py` must write to a working copy first and be checked with `kota_cek.py` before `kota_data.js` is replaced.
- Changing the number of lights, or `visible` on a light, recompiles every shader: seconds of freeze.
- Underpasses and low roads must stay above y = 0.
- A vehicle model that is baked again loses its `_WHEEL` attribute unless it is added again.
- Wheels that turn: `python tools/shot.py --port 8101 --path "/?motor=ybr,skywave" --place kilometernol --w 1920 --h 1080 --js @tools/cek_roda.js --load 90` shows each wheel of two bikes close, as it stands, turned (`&sudut=2`), the difference of the two and the other side. Look at it for every new bike: the count of turning corners that `kendaraan.py` prints says nothing about which parts turn. Tyre, rim and spokes must all show in the difference, and nothing may stick out of the turned tyre. In Git Bash give `--path` a query (`/?x=1`): a bare `/` becomes a Windows path.
- What went wrong with wheels found by shape (`wheel='auto'`), all fixed in `wheels()`: a tyre whose corners are not spread evenly failed the test for being centred and stood still (the tyre itself now always turns); a cast wheel whose spokes, disc bolts and tread blocks are pieces of their own turned only its rim (`spokes=3`: the pieces in the tread, a hub with one spoke on it, and pieces of which at least three alike lie spread round the axle; a brake caliper has no likes and stays); a mud flap that touches the tyre was joined to it, turned with it and moved the axle (islands of the tyre piece that reach past its radius are split off). `spokes=1` takes everything inside the rim, the caliper too.
- The S.I.A.M. N4 is one scanned skin cut by place (`lurus_n4`): the tyre has no skin where the mudguard lay on it, so the upper rear half of the front wheel is the lower front half turned half round the axle, and what is not black (the tip of the silver cover) is kept out of the rear wheel. A scanned wheel is out of round by some millimetres; that is not worth more work.
- `tools/runtest.ps1` belongs to the original game and needs Firefox, which is not installed.
- Field borders (`rice`, `tea`, `farm`) are bent by up to about 55 m, so a field can reach a place you meant to keep free.
- Scatter of trees and houses is seeded with `st.b`. A region that gets a longer road, or a new region placed before others in `DEFS`, moves the plants and houses of every region after it, though not their roads. Look at those regions again.
- Found places are stored by place id. Ids must not contain sample numbers (petrol stations once did and were forgotten whenever samples moved).
- Only some road meshes have the vertex attribute `aK`. A change to the shared road shader that reads it breaks the others: give a variant its own material and its own cache key (`roadMatHutan` in `world.js`).
- A removed or renamed link changes scenery too: Bromo lost its two harbour bays, and some of its roadside trees moved because the random sequence shifted.
- The ground kind of a vertex (`aR.z`, written in `tileGeo` of `site.js`, read by the ground shader in `world.js`) is 200 + rock - dry grass, and 130 + height for beach. A new kind of ground needs both places.
- The ground function is not the drawn surface where a slab lies on the ground: the pavement of a region town is a flat quad from 0.9 to 6 m outside the road edge at `terr + 0.06`, the pavement of Jakarta's main road is 0.14 m above the road and up to 0.5 m above `terr`. A vehicle or a person placed there takes the slab's height (`walk()` in `urban()` of `site.js`, `park()` in `blok.js`), not `terr` or `groundAt`.
- A raycast in a probe must skip meshes that are not shown: every ground tile keeps its coarse versions in the scene, hidden.
- Many statements share one long line. A `//` comment added in the middle of such a line removes the rest of it: use `/* */` there. `node --check` reports it as an error many lines later.
- Walk mode (`turun()`, `naik()`, `langkah()` in `main.js`): on foot `P` is the walker and `parkir` holds the bike, so the world, traffic, places and photo mode follow the walker without changes. Code that needs the place of the bike (its matrix, shadow, headlamp, what other players see) asks `motor()`. Every jump to another place must go through `put()`, which ends the walk; the menu ends it with `naik(true)`. On foot `action()` offers only getting on, so nobody crosses to another area or starts a race on foot.
- The walker is not the rider's model, which has no skeleton and only sitting poses. It is pedestrian model 2 with the rider's picture (the rider and the people are Rocketbox figures with one picture layout and the same head) and the rider's helmet from `w_helm.bin` (`tools/helm.py`), drawn by `people.js` (`pakaian()`, `aku`) with the people's clips `walk2` and `idle`. The jackets are models of their own that fit only a sitting rider, so their pictures are carried over to the picture layout of the rider (`tools/jaket_kaki.py`, `kaki_<jacket>.jpg`) and `pakaian()` in `main.js` draws that file over the walker's picture; until it has arrived the coat is painted in one colour (`KAIN`). A new jacket picture needs its name in `JAKET` of the tool and a new bake. Probe: `tools/cek_kaki.js`.
- Carrying a picture from one model to another that lies round it (`jaket_kaki.py`): the nearest point of the other model jumps from fold to fold and tears the picture. A ray along the surface normal, taking the outermost surface within 12 mm of the first one met, gives a whole picture; the nearest point is only the fallback where the ray meets nothing (21 % of the coat: neck, hem, cuffs).
- The controls page must fit a window 720 px high without scrolling; after the rows for walk mode 11 px are left at 1280 x 720. A new row needs another one to go.
- Look at `ls tools` before naming a new tool: `cek_jalan.js` is the road check, and I overwrote it once with a probe for walking ("jalan" is both road and walk).
- The rider's poses are shapes in `rl_<bike>.glb`: 0 and 1 lean of the body, 2 crouch, 3 braking, 4 foot down, 5 to 8 walking, 9 is set with the plain jacket while no jacket model is on. Shape 10 (elbows in at high speed) is not in the file: `siku.js` adds it when the model is loaded, and gives the jackets (`jk_*.bin`, shapes 0 to 8) the same move as their shape 9. The crouch (`P.tuck`) is already above 1 at 50 km/h under throttle, so anything meant for high speed only needs its own value (`P.siku`).
- Close pictures of the rider in a chosen pose: set `__g.G.manual = true` (the loop stops stepping), set the fields of `P` (`tuck`, `siku`, `foot`, `lean`), wrap `renderer.render` to place the camera, call `__g.draw(0.0001)`. `.work/cek/siku_foto.py` is not in the repository; the recipe is these four steps.
- The three music buttons (`#ytPrev`, `#ytJeda`, `#ytNext`) are shown below the player on a desktop and in the bar on a phone. They cancel `mousedown`, so a click never takes the keyboard focus from the ride. A probe can test them without YouTube by giving `__g.musik` a stand-in `p` with `getPlayerState`, `pauseVideo`, `playVideo`, `nextVideo`, `previousVideo`.
- The music bar `#yt` is shown on every ride. Before any music it has the class `diam`: a small button "Musik" with the play sign and the key. K, D-pad down or a tap call `musik.toggle()`: it starts the link kept in the browser, or calls `ask()` (given by `main.js`: the map screen, then the music page) when there is none. While `#musik` is open, `buttons()` in `main.js` returns its buttons, so the menu keys and the gamepad walk the page.
- Brake lamps are a switch with a short fade (user's wish): on or off, never as strong as the braking. The rider's own is `P.rem` in `step()` (target 1 while `P.brake > 0.04`, on in about 0.1 s, off a little slower), other riders' `r.rem` in `teman.js` from bit 4 of the flags, traffic the `c.brake` that `traffic.js` and `arus.js` already ease between 0 and 1.
- A lamp's glow (`fleet.lampAt`) is paint over the picture, pushed 0.25 m toward the camera: no model covers it by itself, and its strength is in screen values, so what reads by day burns out at night (a core above 1 also feeds the bloom, which spread the brake lamp's red over the luggage). The tail glow is `ekor()` in `main.js`: weaker and smaller with `weather.lamp`, faded out toward the front of the bike, and hidden by three rays against the boxes of the luggage (`muatan()`, made anew after `fitBox`; side cases get a box per side, carrier and box legs are left out). Other riders get no luggage test. `headlamp()` fades toward the side in the same way. Test: `tools/cek_silau.js` (photo mode at night from six sides, with boxes).
- The headlamp beam is a spot light without shadows, and a shadow for it would mean drawing the scene once more per picture: not for this laptop. Its `decay` is 1.2 with `SPOT` = 0.37: with 1.6 the road beside the front wheel burned out to white. To change the fall-off again keep `SPOT = 12 ** (decay - 1.6)`, which leaves the strength at 12 m alone.
- A `//` comment in the middle of a dense line comments out the statements after it: the beam once vanished because `scene.add(spot)` stood behind a new comment. Put it at the end of the line or use `/* */`.
- Button prompts: `tombol.js` and the CSS classes `.kb` (key), `.gp` (gamepad), `.nj` and `.jr` (words for buttons, words for a finger). The body class `pad-on` means that a gamepad was used last, not that one is connected. A hint or toast with a button passes a name from `LAKU` (`{ tombol: 'pakai', text }`, `toast(a, b, 'peta')`) and never writes a key into its text; in the key lists every `<b>` is drawn as a key. All three versions are in the document, so `textContent` gives them all: read `innerText` in a probe.
- First person (`G.view === 2`) is set per bike by `kokpit.js`: it reads the helmet and the hands from the rider's model at load and gives the middle of the head, how each shape moves it, and the look down angle (0.10 to 0.27 rad, so that the grips are near the bottom edge). The camera sits `BACK` behind the middle of the head, against the direction of the look. A new bike needs nothing. From the real eye the grips are 58 to 76 degrees down, so do not move the camera to the visor.
- With a jacket on, `rider.geometry` is a smaller model without `userData`; the whole one is `rider.userData.full`. Read measured data (`userData.mata`, `userData.siku`) from `rider.userData.full || rider.geometry`.
- In first person the player's rider is drawn without his head: the rider's material and every jacket material `discard` what lies within a ball round the middle of the head (uniform `uMata` = radius squared, 0 = off; `MATA` and `tembus()` in `main.js`). A new rider or jacket material that lacks it fills the picture. Looking back, the radius grows and the whole rider is left out. The ball must be round the head, not round the camera, or a look to the side cuts the shoulder open.
- Pictures of first person: `G.manual = true`, `G.view = 2`, set `P.v`, `P.lean`, `P.tuck`, `P.foot` and `look.x` with `look.t = 9`, then `draw(0.05)` forty times (the field of view eases in) and take the picture. Check straight, leaning, crouched, stopped, a look to the side and back, with and without a jacket model.
- Five bikes have no mirrors in their model and get them from `mirrors()` in `main.js` (`MIRROR`: cub with round chromed ones, cb, naked, mt, rxk). The housing is a shell that is widest at the rim on the rider's side with the glass set into the rim, and it is turned so that the rider's eyes (from `kokpit.js`) see straight back in it. A block with the glass as a plate behind it looks fine from outside and wrong from the saddle: check built parts near the handlebar in first person too.
- Online riders by area (the numbers behind the group and area buttons of the map screen, `ramaiUI()` in `main.js`): the rider's look carries the area as `a`, the server counts the looks by it and sends the counts to every page in its `n` message (`at`), so offline players see them too. A look holds 8 values at most; 6 are used. To try it without a second player: a local server (`npx cf dev -- --port 8787 --var DEV:1 --persist-to <empty folder on D:>` in `server/`), the game with `?mp=ws://localhost:8787/touring-fun-mp/ws`, and riders from a Node script that opens a WebSocket with the header `Origin: http://localhost:8101` and sends `{"t":"on","look":{"a":"banten"}}`. Riders that send made-up position frames are counted where those positions are (0, 0, 0 is Puncak). `server/test.mjs` uses up the day's messages: start a fresh server for anything after it.
- A bike is built in two places: `setBike()` for the player and `rival()` for race opponents and online riders. A helper that both call (`mirrors()`, `findLamp()`) must get a new argument in both; a missed one once stopped every race start on four bikes with a dark screen and `busy` left on. After a change to anything that builds a bike, start a race with opponents on one bike of each kind.
- The menu is walked with a gamepad from button to button (`move()` in `main.js`); a slider or other input is never reached. A control that needs one gets buttons beside it, as the hour has (`#jamM`, `#jamP`). Small buttons at the ends of a row are skipped by up and down unless they count as their whole row (`.jamset` in `move()`).
- Photo mode: L, L3 on a gamepad or the touch button Lampu switches the lamps of the own bike off (`G.padam`, read in `draw()` of `main.js`: no tail and headlamp glow, no turn signal, the headlamp light at strength 0). They are on again when the mode is left. Test: `tools/cek_foto.js` (chapter 6).
- Photo mode on a gamepad: LB turns the hour back and RB forward (`foto.js`). Tilting there was dead for a long time because of a `//` comment in the middle of the line: after an edit, look at what follows a `//` on the same line.
- A new bike needs a row in `SISI` (`samping.js`): inner side, bottom and middle of the side panniers. In bike space +x is the left side, the exhaust is on the right (up to x = -0.30 at y = 0.5 on the sport bikes), the rider's heels reach back to z = -0.45, and at the Racing lean (`maxLean`, up to 0.93) a point is above the road only when y / x > tan(lean).
- A route with many hairpins gets shorter when it is smoothed, and `siteLine()` then scales the whole line back up to its old length: every place, canal and street moves by up to 25 m. Divide the route by that factor in the definition (see `banten`) and check a few road samples against the coordinates you typed.
- For a mountain road the easiest land formula is a height per route point: `tinggi2` in `sites.js` blends the heights of the route points, the points between them and extra points beside the road (`TEPI`). Smoothing of the road height reaches about 100 m, so a road that must be exactly level (next to `lantai`) needs level control heights 100 m further.
- `VegList.build()` gives a mesh without a useful bounding sphere. `site.add(mesh, far)` then hides it for good, without a warning. Set `geometry.boundingSphere` by hand (`kebun()` in `banten.js`).
- `site.gerak`: a list of functions `(dt, camera)` called every frame while the region is shown (moving aircraft, clouds).
- A stop function in `rias.js` that returns `false` gets none of the usual tables, carts and pots.
- The name on the signs of a side road comes from `tujuan(L)` in `terrain.js`; the link from `banten` to the main map says Sukabumi there, because it comes out on that coast.
- Riding away from the road in a probe: `__g.put()` near the point, then set `P.x`, `P.z`, `P.yaw` and `P.y = T.groundAt(x, z)`; `__g.G.auto = () => ({ x, g, b })` replaces the rider's input. A list of points to steer to finds steps, walls and gaps in a paved street in a second.
- In Git Bash on Windows `sed -i` turns CRLF files into LF. Restore the endings afterwards, or edit with Python and `newline=''`.
- A new row in the menu column costs about 33 px (see the note on the start menu's height below). `choice()` in `main.js` needs an element `<id>2` for the variations, also when a row has none. A stored option that changes its meaning is migrated where it is read (`LAMA` in `samping.js`).
- The race opponents ride the player's bike data (`B.top`, `B.acc`) along `racingLine()`. The level (`TINGKAT` in `race.js`) scales their speeds by one factor and their acceleration by its square, so the lap time grows by 1 / factor on every bike and circuit; the corner speed alone is not enough, because the straights are limited by `B.top`.
- The opponents' pace depends on the player (`gap` in `Race.update`): with the player 160 m or more behind, their laps are 5 to 13 % longer than with the player beside or ahead of them. Compare lap times only with the player in the same place.
- Lap times of the field need no riding: `new Race()` from `race.js`, `begin(...)`, then `update(1 / 60, { s, d: 60, v: 0 })` in a loop.
- The petrol station name is built from the region id; one special case for Bandung is written into `terrain.js`.

- Every text a player reads goes through `bahasa.js`. Indonesian is the source and the key: write the Indonesian text in the code and add `'Indonesian': 'English'` to `KAMUS`. Set a text with `tulis(el, x)`, make a text node with `simpul(x)`, an attribute with `atribut(el, name, x)`; `x` is a string, `['text with {0}', value]` or a function. Never `textContent =` for such a text, or it stays in the old language after a switch. Static text in `index.html` is found by itself if its exact text is a key. Place names are not translated.
- A new screen needs: its id in the list in `show()` and the first button in `first` there; a branch for `Escape` in `press()`; and, if it scrolls, the rule in `move()` that the controls page uses (up and down scroll, left and right walk the buttons).
- The start menu now ends at 603 px of 720 (645 with the second button row); the key list moved to the controls page (`kontrol.js`, table `ISI`). A gamepad cell of two entries there holds type A and type B; both are in the page and the body class `pad-b` shows one.
- Gamepad while riding (`input()` in `main.js`): X and B are the turn signals, LB puts the bike back on the road, RB is the horn, A accepts a prompt, Y the camera. Type A (`opt.pad === 'a'`): triggers are throttle and brake, the right stick looks. Type B: the right stick is throttle (up) and brake (down), no stick turns the camera, LT looks left, RT right, both back. Photo mode has its own state (`'foto'`) and its own buttons in `foto.js`.
- Number plates: `PLAT` (rear) and `DEPAN` (front) in `plat.js` hold height, z, lean and scale of the plates per bike; a new bike needs a row in both, found with close pictures from straight on, from the side and at an angle. A front plate between the fork tubes must sit in front of them, or the tubes cut through the text. The Super Cub model has plates baked into its texture at the rear and on the basket, which ours cover. Fleet plates are one instanced mesh, drawn for motorcycles nearer than 36 m.
- Kota Sutera is typed with its boulevard at e = -620 and moved as a whole by `GESER` in `sites.js` (`geser()` in `banten.js` wraps the context `C`). Code of the estate must place everything through `C` and take its numbers from the typed frame; the kerbs of the boulevard follow the built road, so the route must move by the same number.
- The estate carries no name in the game, by the user's rule: no row in `places` or `jalan`, no letters on its gapura, and the cluster gates read BLOSSOM and ALBI. Do not add its name back to a map, board, sign or toast. For pictures use coordinates: `lihat:banten:-77,588,34,180` (gapura), `lihat:banten:-96,790,24,90` (cluster gate).
- New land on the main map outside the height field goes into `pantai.js`: `terr`, `groundAt` and `paved` ask it first for z > 4281, and `mulut(x, z)` marks the mouths of its roads in the sea front. Anything placed along the sea front (lamps, rails, benches, walls, kerbs, traffic lanes) must leave the mouths free. `HT`, `kota_data.js` and `kota_utama.json` stay untouched.
- The city uses one shared random stream. To leave out a plant, sink it to y = -60 instead of skipping its `r()` calls, or every later tree moves.
- A `VegList` mesh needs its bounding sphere set by hand. Far trees in cells of 160 to 240 m; cells of 80 to 120 m added about 20 draw calls at the wave bridge.
- A road strip a few centimetres above painted ground needs `polygonOffset`, or it flickers from far away.
- `winding()` switches the sway of the road off within 170 m of any `near` or `lurus` point. A new `near` point in an existing region therefore changes its road hash unless it lies more than 170 m from the road; `nearestAny` still finds the right stretch from there.
- Add a new tunnel after all existing `spur` calls at the end of `terrain.js`, so the existing side roads keep their places.
- The built road lies about 1.6 % further out than the typed `route` (it is rescaled after smoothing). Take the positions of places and landmarks from `jalan.mjs <id>`, not from the typed numbers.
- A mountain in `land`: subtract its foot from the control heights and add the mountain afterwards, or the blend counts it twice.
- A look-out place: give `view = 1` in its row, or a stall may stand in the view.
- While other agents have browsers open, one cost measurement is worthless (the same spot varied by 1.8 times). Measure in interleaved rounds, or switch the new objects on and off within one page.
- A world map label can be moved per region in `dunia.js`; a new dot between two others needs it (Bali, Bali Timur, Lombok).
- A side road for a new neighbour on a finished region: use `cabang: { <id>: [e, n] }` in its definition instead of a new `near` entry (Bromo has one for Malang); it does not stop the sway of the road.
- The land within 72 m of the road is held close to road height. A gorge or cliff must lie at least 75 m from the road.
- A region with `hutan` uses the heavier forest road material on its whole road, not only in the forest.
- `petak` is called with a margin `m`: return true only for `m > 0.5` to keep trees out without changing the colour of the ground.
- Two agents that add a region both invent helper names in `sites.js` (`TITIK3`, `tinggi3` clashed at the merge): give each agent a suffix of its own in the brief. `gabung.py` fails on two insertions at the same place; put those lines in by hand after the base line that stood before them.
- After the merge of a region, test a map jump to every place: a look-out (`lihat`) on a slope lets the bike roll away (Jodipan did). Move the point to level ground beside the road.
- Region buttons (`#isle` in `index.html`): six columns, eleven areas in two rows. A second petrol station in a region needs a name of its own (last lines of the place loop in `terrain.js`).
- Bikes: a row in `BIKES` (`main.js`), its kind in `siluet.js` (`JENIS`), plates in `plat.js`, a line in `CREDITS.md`, and the files `p_<key>.glb/.jpg`, `rl_<key>.glb`, `jk_balap_<key>.bin`. All jackets use the shape `balap`, so no other `jk_` file is needed. The bike selection screen is `pilih.js` (state `pilih`); only its button "Pilih" stores the choice.
- The electric bikes carry no maker's name in the game: "Listrik 1" (key `ola`), "Listrik 2" (`siam`), "Listrik 3" (`kurir`). `namai()` in `siluet.js` adds the lightning mark.
- Rider poses of the six bikes of December 2026, to repeat a fit: `python -P tools/lengan.py ola pcx --up 0.03 --back 0.0 --hand -0.025 -0.085 -0.12 --foot 0.09 -0.035 -0.09`; `ola skywave --up -0.02 --back 0.02 --hand 0.02 -0.075 0.065 --foot 0.14 0.05 -0.05`; `ola siam --up -0.015 --back 0.1 --hand -0.022 -0.07 0.05 --foot 0 0.035 0.0`; `ola kurir --up 0.08 --back 0.03 --hand 0.005 -0.12 0.015 --foot 0 0 -0.1`; `cb125 ybr --up 0.015 --hand -0.02 0.0 0.025 --foot 0 -0.035 0.07`; `cb125 bros --up 0.11 --hand 0.075 -0.005 -0.022 --foot 0 -0.1 0.09`.
- Every new kind of material side or mirror on a bike compiles a shader once, about 0.2 s. Compile ahead with `renderer.compileAsync(bikeRoot, camera, scene)` while `pasca.main` is the render target; the target is part of the shader.
- `riderRoot.visible` is set to true in every `draw()`: hide the rider after that line. Headlamps are skipped when `__g.camera` is behind the bike, so check them in the selection screen and not with a camera override.
- `tail` of a bike is both the lamp position and the anchor of the top box. Give `rak` (z of the rack) when the lamp hangs on the mudguard.
- A wheel cut out of a model by radius takes the mudguard with it: test the texture colour too, and look at the result with `material.spin.value` at about 2.
- The source files have CRLF line endings. A Python or node text replacement with `\n` in the search text silently changes nothing.
- Elbows in at speed (`siku.js`): the elbow may end no closer than 30 cm to the middle of the rider when it sits beside the body (narrow handlebars: cb125, ybr, rxk, vino), 20 cm when it is in front of it (r15). Without that floor the arms go into the chest. To look at it: set `P.tuck = 1; P.siku = 1; P.foot = 0` and call `__g.draw(0)` in the same task, with a camera in front of the bike.
- The drawn land of a region ends 1198.5 m from its middle (`SGRID`), although `terr()` goes on. What stands beyond that edge needs ground of its own: the terminal of the airport in Banten stands on a slab that starts at n = 1199, 3 cm below the plain so that it does not flicker where the two overlap.
- The airport (`bandara()` in `banten.js`) is typed in u, v (metres along and north of the runway). The terminal uses `pt(o, a, r, t)`: a point r metres outward and t metres sideways from a middle o at angle a (0 = toward the runway). `muka()` turns a face toward a given direction, so the order of its corners does not matter. Pictures from the air: a camera override as in `tools/banyak.py` (`FREE`), with `userData.far` of the far objects raised.
- A builder that adds random things to a finished region takes a random stream of its own (`rng(n)`), also for `C.pohon`, which draws from `C.r`. One more call on the shared stream changes everything built after it.
- The map screen must never call `prepare()`: it takes 0.6 to 3.8 s per region (Bali most) and froze the menu on the first look at each region. `siteMap()` in `main.js` paints the land picture in slices of 10 ms (`todo`), from `terr()`, which gives the land without the road for a region not yet visited. The minimap finishes the picture of the rider's own region at once. A map jump prepares the region in `world.enter()`, behind the fade.
- A place taken out of `places` stays in the saved list `found` of old players; `main.js` drops unknown ids at start so the count "x dari y" stays right.
- `PETAK2` rectangles keep chance trees and houses out. When a built area grows, grow its rectangle too, or trees stand in the streets.
- The plot of the house with more detail in Blossomville is one constant (`HUNI` in `banten.js`). No house carries a number or a name.
- `Props.house()` (`../props.js`) takes no random number of its own: its variation (shade of the wall, age of the roof, band, windows, pots) is hashed from the width and length, which the callers already draw at random. A new `r()` call in `house()` or in the village loop of `site.js` would move every house and plant after it.
- Near detail of a house goes through `this.rinci()`: a second `Props` that `build()` returns as a mesh of its own with `userData.far = DEKAT` (120 m) and no shadow. `Site.add(o, far)` keeps the smaller of the two distances. Anything laid a few centimetres over a wall (the painted band, side windows) belongs there: from farther than about 300 m it flickers against the wall.
- The wall of a house is the region `plaster` of the atlas times the vertex colour, so the picture holds only light and dark (blotches, drips, cracks, moss at the foot). A house wall shows the lower 72 % of it. `house()` strengthens the callers' pastel colours by 1.45 around their grey and caps them at 0.94: nearer to 1 a wall burns out to flat white in the midday sun, which is what made the villages look flat.
- The buildings of `malang.js` (and of `lawu.js`, which shares the material) have a surface kind per vertex. `TEMBOK` (7) is a painted wall in the weather; `tembok()` in `jodipan()` also darkens the lower vertices of a wall, which reads as shade at the foot for the price of nothing.
- `site.add(mesh, far)` measures the distance from the rider, not the camera, and ignores the mesh's rotation. `lihat:` in `banyak.py` leaves the rider on the road, so people, parked motorcycles and small meshes more than about 150 m from the road are missing in such a picture: put the rider near the camera.
- With `G.manual = true` nothing is redrawn until `__g.draw()` is called.
- People models `h1` to `h4` are all men. Kinds 4 (woman with headscarf) and 5 (older man in batik) come from `orang.js`. A sixth value in a `stand` row picks the kind; `C.orang` does not pass it on, so push to `site.stand`.
- Sitting people: the clip `sit` puts the hips 0.45 m high; the chair `w_kursi` (fleet type, faces +z) has its seat there.
- Frame times of two versions on a busy machine: open both in two tabs of one browser and measure in turns. Separate runs differed by up to a factor of three.
- A steering probe that turns a corner of a 6 m street at 7 m/s hits the houses: slow to about 2 m/s near each steering point.
- `rtk` shortens command output and breaks `grep` patterns with braces such as `.{0,80}`; use a small Python search.
- Gyro tests: headless Brave answers `DeviceOrientationEvent.requestPermission()` with `denied` even after a real click. Replace it in the page (`DeviceOrientationEvent.requestPermission = async () => 'granted'`), send `new DeviceOrientationEvent('deviceorientation', { beta, gamma })` by hand and set the screen angle with `Object.defineProperty(screen.orientation, 'angle', ...)`. The sign of the lean on a real phone cannot be checked this way.
- A small screen over the start menu (`#kontrol`, `#kopi`) is a `.screen`: add its id to the list in `show()`, its first button to `first` there, its state to the Escape branch of `press()` and to `diMenu`. Then keyboard, gamepad and B work without more code. `#musik` is not built this way and cannot be used with a gamepad.
- `.fs` buttons switch the full screen; a child with `.fsT` gets the words, paths `.m` and `.k` are the two icons (body class `fson`). `body.nofs` (iPhone) hides them all. The portrait screen `#putar` asks for its button (`.ya`: the button also turns the picture, which turning the phone by hand does not replace); the texts that ask to turn the phone (`.tak`) show only with `body.nofs`. `body.touch` and the handlers of `.fs` are set at the end of the start-up, so `#putar` never shows while the game loads: to photograph it, add the class `touch` by hand in a portrait window narrower than 700 px.
- The start menu's last row holds three buttons at most (128 px each at 1280 px).
- The site icon is `jalan-desa/assets/ikon.svg` with `ikon.png` (180 px, for phones), linked in `index.html` relative to `<base>`, so it also works under `/touring-fun/` on the site. Without these links the browser shows the icon of the site around the game. The pictures of Noto Emoji are under `2D/` in its repository.
- The game installs as an app: `jalan-desa/assets/manifest.json` (its `start_url` and `scope` are `../../`, relative to the manifest, so they fit `/` here and `/touring-fun/` on the site), the icons `ikon-192.png`, `ikon-512.png`, `ikon-topeng.png` (maskable: the bike stays inside the middle 80 %), and `sw.js` beside `index.html`. A service worker rules only its own folder and below, so `sw.js` cannot move into `jalan-desa/`, and the site's `build.sh` must copy it. The site serves the page as `/touring-fun`, without the last slash, which is outside the folder `/touring-fun/`: an installed window then shows a bar with the address, and the worker does not rule the page. So `build.sh` writes `/touring-fun` into the manifest's `id`, `start_url` and `scope` and sends `Service-Worker-Allowed: /touring-fun` for `sw.js` (file `_headers`), and `pasang.js` registers the worker with the page's own address as scope in that case. Check a release against the built site, not only the development server. `tools/ikon.py` makes all icons from the two Noto files.
- `python tools/cek_pwa.py --url "http://localhost:8103/touring-fun?pwa=1" --sajikan <the site's build folder>` serves a built site the way the host does (`/touring-fun` is the page, `/touring-fun/` is sent on to it, `_headers` is obeyed) and reports the scopes of the workers, which worker rules the page, what the manifest names, and whether the page opens again with the network cut. `ruledBy: null` means the worker does not rule the page and there is no offline copy. `--profil <folder>` keeps the browser profile, so a run before and one after a release is a visitor who comes back. Against the live site: `--url https://<host>/touring-fun`.
- `sw.js` asks the network first and answers from its store only when the network fails, so a release is never held back. It keeps only full answers (status 200, not opaque, no `Range`) from the game's folder and the three hosts in `LUAR`, never `stats`, and deletes only stores named `touring-fun-*`: the site's tools keep their models in the same origin's stores. It is registered over https only; on the development server add `?pwa=1`. Offline works from the second visit on (the first one only installs the worker).
- Install screen `#pasang` (`pasang.js`, wired in `main.js`): `terpasang` is asked once at the start, because `display-mode: fullscreen` is also true in a tab after the full screen button. Headless Brave fires a real `beforeinstallprompt` on localhost; `Page.getInstallabilityErrors` and `Page.getAppManifest` over CDP check the manifest. An offline test: load twice with `?pwa=1`, `context.set_offline(True)`, load again.
- The corner buttons of the start menu (`#pojok`) lie over the menu column below 700 px of width unless their labels are hidden (`font-size:0`, so that screen readers still have the name).
- The QR code of `#kopi` is a fixed SVG path in `index.html`, made once from the address with the Python library `segno` (version 3, level M, rows of modules as `M x y h n v1 h-n z`). When the address changes, make it again and read it back from a screenshot with `zxing-cpp` (`zxingcpp.read_barcodes(PIL image)`); both libraries install with `pip install --target` into `.work/tools/py`.
- Brave on Android keeps motion sensors shut by default and shows no question (brave-browser issue 30076): `deviceorientation` never brings a value until the rider allows Settings > Site settings > Motion sensors. `gyroGagal` in `main.js` says so when `navigator.brave` exists.
- A bike model `p_*.glb` is one merged mesh with colours per corner. To take a part away (the blank plate of the R15), find its triangles by a box and their colour and write the same corner three times into the index buffer; the file keeps its layout. Keep a copy of the model first.
- A rigged Sketchfab model of several objects (the cat): in the converted glTF every skinned mesh hangs under the armature and the objects' own scales stay behind on empty sibling nodes, so smaller objects (the eyes) land in the wrong place, in three.js as well as by the glTF rules. Bake the pose yourself (joint world matrix times inverse bind matrix) and first scale such a mesh by the ratio of the empties' scales; check with a drawing from three sides.
- `barang(C, type, e, n, yaw, y)` in `banten.js` places one still model of the fleet (`w_kursi`, `w_kucing`). Such a model is a glb with nodes `L0` and `L1`, `COLOR_0` with alpha 255, `TEXCOORD_1` = roughness and metalness, and a jpg of the same name.
- A new player bike (done for `cb125`): convert with `tools/kendaraan.py` (a `MODELS` entry `p_<key>`; a GLB named `scene.glb` in its folder is read directly; run with `python -P`, because `-I` hides the numpy that is installed per user), fit a rider with `tools/lengan.py` from the bike with the closest seat and bar, then add the key to `BIKES`, `HEAD`, `MIRROR` (if the model has no mirrors) in `main.js`, `SISI` in `samping.js`, `PLAT` and `DEPAN` in `plat.js`, the menu note in `bahasa.js` and `CREDITS.md`. Then mark its paint: a rule `tools/cat/<key>.json`, written into the model with `python -P tools/cat_motor.py <key>` (the top of the tool says how to find a rule), and look at the bike with every part of `modif.js` on (`tools/cek_modif.js`); `cocok()` there decides which parts it may carry.
- `kendaraan.py` options found with that bike: `upright=1` turns a model that leans on its side stand upright (measured from the rear tyre; `cut` boxes apply after it, in the file's units, nose at +z); `spokes=2` is for real wire spokes (the older box test let a brake lever turn with the wheel); `tile=896` with `size=2048` fits two pictures and the colour patches into 2048 x 1024.
- Fitting a rider: first compare the sole with the top of the peg and the underside with the seat and set `--up`, then add the same amount to the up value of `--hand`.
- `headlamp()` tests the game's own camera: with a wrapped camera in front of the bike no headlamp glow shows. Use `look.x = 3`, `look.t = 9` in the riding view. `launch(mode)` takes only the mode; the circuit comes from `opt.track`.
### Found while building the six regions that complete Java

Road and land
- A hairpin given as one route point is rounded off. Stacked legs 80 to 90 m apart with a radius of 20 to 34 keep their shape; a wide turn needs two points.
- `spur` (the side road to a tunnel) goes to the side where the land is near road height, and may choose the inside of the loop. Steer it with height points beside the road and a straight stretch of road, with a shop on the wrong side, or with a small hill as a height point on the wrong side. Karst or `wall` round the wanted tunnel sends it to the other side.
- The ground is a 3 m grid: end a level deck on a grid line or its edge sinks. Marks with `at` and pad 0 take the ground height; with a pad, a wrong y digs a crater.
- `petak` above 2 removes trees and houses, above 0.5 only trees. `lapang` is true where a town must stay empty, and only a region with `city` reads it.
- Each round lake makes its own rim (it rises again from the rim to 1.45 times the radius and hides what stands just outside); lakes must not overlap. Set a known water level with `Object.assign([...], { fix: y })`.
- Over a river at sea level (`kali`, `dasar`, `datar: []`) lay a ribbon of `waterMat` at y = 0.16, wider than the bed, or white surf shows at the edges.
- `wall` above 0 in a region with `sea` draws yellow and black stripes next to a beach or low land, and grey patches with yellow borders far inland. Leave `wall` out and build the rock as a mesh.
- `titian` also serves river bridges at sea level: return the road height where `kali < 11` and the road is within 40 m, with a steep bank there. If a bridge lies over the end of the loop, start the search for bridges after it.
- `rice` changes the land through `terrace`, so moving a field also moves the road a little: run the road check again. `farm` with plain noise puts crops on beaches and look-outs: limit it by shore distance and by circles of 100 to 130 m round the places.
- Many small hills make many ground tiles visible (217 draw calls against 20 in Malang). Hiding the tiles that cannot be seen from the rider was the largest single saving for Merbabu and Pacitan (`balikBukit()` in `pacitan.js`). A free camera or a `top:` picture then shows missing ground; that is not a hole in the game.

Two links between one pair of areas (the tunnel at the mangrove of PIK to the airport in `banten`, beside the older one at Cisiih)
- The second link carries `via: 'bandara'` on both side roads. `spurTo(id, to, via)` finds the right one; `cross()` passes `L?.via`, and `tools/cek_daerah.js` takes `tautan=banten-puncak-bandara` and reports `WRONG MOUTH`. The world map and the travel book count the pair once.
- In Banten it is an ordinary `cabang` point (`cabang.bandara`). `spur()` has a sixth argument `sisi` for the side of the road: on a flat plain both sides cost the same and it takes the left.
- In Jakarta `spur()` cannot search (city and `pantai.js` land), so the road is laid by hand as two streets (`RUAS`) in `pantai.js`; a new street there gets ground, paving, auto steer and maps for free, and needs `terus` where it goes on without a junction, or auto steer brakes at its end. A side road outside the height field must be pushed to `mainSp` after `carve(null...)`. Two roads that overlap at a fork need `cabang` in `bantu.js`, or auto steer never lets go of the first one: there the rider's own steering picks the branch.
- `lihat:` in `banyak.py` is under the sea at the mangrove (`terr()` is the sea bed beside the road). The label of a link on the area map reserves only 120 px. Toasts in a probe are queued: read `#toast` over several seconds.

Look-outs and pictures
- A summit stays in the picture from a look-out only up to about 22 degrees above the horizon: move or lower the mountain.
- A look-out pad hides what lies steeply below it. Terraced sights must step down from the road; going uphill they cannot be seen from the bike.
- A look-out on a bend faces along the normal of its own sample: moving the place 40 m along the bend turns the whole platform. Print `T.pos(p.s, p.side * (T.halfW(p.s) + T.SH + d))` for d = 20 to 60 with its height to find the rail and a good `lihat` point; a point typed from the route can fall beyond the rail.
- `lihat:` in `banyak.py` puts the camera on the ground, so over a lake or river it is under water: use `top:` or free camera points.

Code
- `Math.sin(Math.PI * i / n) ** 0.7` can be NaN at i = n. One NaN hides the whole mesh; the only sign is the console message "Computed radius is NaN". Use `Math.max(0, ...)`.
- `stoneMesh` is single-sided: draw an open surface twice, with both windings. `kulit` (`pangandaran.js`) gives smooth normals and rock looks like dough; flat normals per triangle with colours per corner (`batu()` in `pacitan.js`) read as stone.
- For a cliff mesh wider than about 30 m the `CADAS` surface draws moss in big blotches like camouflage. Surface kind 0 with vertex colours looks better. Bend the ends of the mesh back into the hill, or it looks like a slab.
- `site.puffs` is created after `rias()`. Calling `site.plume()` from a region builder throws, and the region then stays half built. Use `smoke` in the entry.
- A region file that needs a helper of another region file gets it through one `export { ... }` line at the end of that file, never by a second definition.
- `site.add(mesh, far)` measures from the mesh position plus the centre of `geometry.boundingSphere`. An InstancedMesh must therefore sit in the middle of its own piece, or it stays hidden while its `addObb` boxes remain solid (houses that are solid but invisible).
- Rails typed as straight lines block a road that bends at a bridge abutment. Take them from the built samples, then test every sample of the road with `boxHit`.
- A place's stand must be on level ground, or the bike rolls after a map jump. For probes set `__g.opt.cars = 0` before `teleport`: stopping `traffic.update` leaves parked cars on the road.
- The twin decks of Suramadu are one loop: `titian` gives both the same height, their centre lines are 24.3 m apart and they are drawn as one bridge. The closest-parts warning of the road check (24 m) is those two decks.
- The world map (`dunia.js`): labels have fixed positions in `TITIK` and a leader line to their dot; "Kamu di sini" finds a free spot by itself (`sini()`). Test with `tools/cek_dunia.js` (chapter 6).

Tools
- A command that runs longer than about two minutes moves to the background, and a browser command started after it overlaps with it. Keep sheets small (nine pictures take 70 to 120 s) or wait for the first to end.
- In Git Bash `--path "/"` reaches Python as a Windows folder and the page does not load: write `--path "/?x=1"`. `$!` is not the Windows process id; take it from `netstat -ano`. On Windows a sheet named `V6` and a picture named `v6` are the same file.
- For a lap: set `__g.opt.cars = 0` and empty `__g.traffic.v` before every step; `G.auto` returns `{x, g, b}` and can steer.
- Cost: measure spots in turns within one page, several rounds, and report the lowest and the middle value of each; other agents load the machine.
- Positions: Nominatim refuses after a handful of queries, and Overpass answers 406 to a browser-like user agent. One Overpass query (`overpass-api.de`, a short plain user agent, `out center tags`) for the whole area gets every position. Geotagged photos on Wikimedia Commons (`list=geosearch`) help where OpenStreetMap has no name.
- `tools/gabung_daerah.py <id> <base folder>` skips files that are not in the base folder and keeps untracked files that the main folder already has: a second-batch worktree carries an older `index.html` and older region files, and an earlier version of the tool copied them over the main folder's. A line that an agent added to another region's file (an export line) is then added by hand.

### Found while taking the game to Sumatra

Land, water and views
- `terr()` gives the raw `st.land()` until `prepare(st)` has run. An offline script must call `prepare(st)` first, or look-out pads and road banks are missing.
- A look-out pad is levelled to the built height of the road (`PLACES[..].y`). From a flat pad the camera sees only what lies above about 20 degrees below the horizon: the land must fall right behind the fence. The `lihat` point lies between the lay-by and the rail. Print the ground along the line of sight to see what hides the view.
- The land beside the road is limited to a slope of about 0.56 within 72 m: a real cliff is a mesh of its own in front of the slope.
- `lakes` with `fix` digs only relative to the land: on high land the lake is much smaller than its radius, so lower `land()` round it as well. `datar` runs after the lakes are dug and fills them again.
- Fog hides everything beyond about 1500 m, `smoke` plumes too. A far island or shore needs a material of its own with `fog: false` that mixes in `vegU.uFogC` (`selat()` in `lampung.js`). A lake seen from high above disappears in the haze in the same way (`sumbar.js` lays a thin sheet of the lake's colour over it by day).
- `hutan` ignores `bald`: multiply it by `1 - pandang(...)` to keep a view open. Weeds grow through paving unless it is covered with `site.bareL` circles.
- A `towns` circle at a harbour makes the road there `VIL`, and the harbour is then built elsewhere without a warning. Keep the harbour's side road outside every town.
- A harbour in a region without `sea` becomes a round bay with its own water. `carve()` once left a 5 m bank behind such a basin where the side road ended in land (fixed with a `Math.min(1, ...)`); if a harbour looks walled in, look there.
- `site.spot(x, z, m)` also asks `petak` with the margin: inside your own `petak` areas it is true, and houses or trees placed through it go missing without a warning (a margin of 3 emptied a whole beach, 1 brought the trees back).
- A `marks` entry with pad 0 takes the ground height; a pad at a cliff edge turns the cliff into a 0.55 slope. Level the land in `land()` instead.
- Steep ground looks like stretched grass: `karang()` in `sabang.js` lays a rock skin over steep land and can be reused.
- `smoke` is almost invisible by day over pale ground; sizes of 0.12 to 0.2 and the small shader change in `jaboi()` (`sabang.js`) make it read as steam without more draw calls.
- A new stretch in the middle of an existing route (Tanjakan Sitinjau Lauik, `SITINJAU_SB`): keep the sway of the rest with `ayun[3]` and `ayun[4]` (the shift is the old line's length minus the new one, measured before the sway is added), fix the tunnel with `jangkau`, and compare the road samples outside the new stretch with a dump from before. With these the rest of Sumatera Barat moved 1 m at most.
- The built road is scaled to a whole number of samples and can lie 1 to 2 % further from the region centre than the route points (Sumatera Barat: 1.66 %). Height points, masks and furniture for a tight bend are placed from the road as built (`.work/offline/<id>/road.json`), not from the route points: `TIKUNGAN_SB` is the bend as built.
- A steep climb (Sitinjau Lauik, 12 to 16 % over 250 m): the road's heights are the land's, smoothed over about 40 m each way, so a steep stretch shorter than 150 m never reaches its grade; make it long and even. Where the land is a weighting of points (`tinggi_SB`), the point that is added halfway between two route points spoils an uneven profile: leave it out for that leg and give heights on the built road instead (`KAKI_SB`, coordinates from `road.json` of the offline check). Changing only heights keeps every sample in plan where it was; check that with the dump from before. The bike cannot leave the ground, and the weakest bike (acceleration 3.8) loses 0.9 m/s² on 16 %.
- A hairpin that must climb: inverse-distance weighting of the two arms makes the bend a flat shelf with a step on the far side. Shape the land of the bend as a ramp by the angle round its middle (`tikungan_SB()` in `sites.js`).
- A slab laid on the ground (`sitinjau()` in `sumbar.js`) is finer than the land's grid, so the land shows through it on a slope: take the highest of five ground heights 0.9 m apart at every corner.
- `spur()` may send a tunnel to the inside of the loop and away from its neighbour (`sumbar` to `toba` points south). It works; the direction of a tunnel is not shown anywhere.

Code
- `site.solid(x, z, r)` and the tree trunks have no height: a pier made solid with it stops a rider on the deck above (Kelok Sembilan, three falls in one lap). Under a deck use `addObb(x, z, w, l, yaw, top)` with `top` below the deck; without `top` a box is a wall of endless height, which is right for a parapet and wrong where another road passes above or below.
- The sun is a disc drawn by the sky shader (`langit.js`, `uSun`, `uC`) and only while time runs (`Waktu berjalan`); it rises in the east at 5:45 and sets in the west at 18:00. Low in the sky it is larger and orange, and there it replaces the sky behind it (`uD`, `uK` from `waktu.js`): added to the bright sky of dusk it bleached to a small white dot that nobody took for a sunset. A fixed sky from the menu has no disc.
- I cut a line in two again with a `//` comment in the middle of it (`langit.js`: the sky pictures were no longer bound and the sky went black). In the long lines of this code use `/* */` for a comment that is not at the end.
- Tugu Kilometer Nol was first built with two hoops side by side in one plane, after a single photograph taken from the front. The real monument has two upright rings that cross at right angles (`RODA(k)` in `sabang.js`), with the four ribs in the corners between them (`SUDUT`). Before building a landmark, find a second photograph from another side or from the air, and look at the result from above (`tools/cek_keliling.js`).
- A `lihat` point on a slope lets the rider roll away after a map jump (31 km/h at Puncak Geurutee): keep it on the level part of the pad. The stock stalls of a lay-by stand on the pad too: look at the resting view of every `lihat` point; a probe that tests `trunkHit()` round the stand, the camera 5.5 m behind it and the ground in front finds a clear spot a few metres away.
- Bright `pju` lamps right in front of coloured letters wash them out: strength 0.2 and an `emissiveIntensity` of about 0.3 work better.
- Wide lattice or bands in front of glass: a plain one-sided material with `renderOrder = -1` (Museum Tsunami: 21.0 to 17.9 ms).
- The material from `malang.js` is double sided and turns the normals of back faces: smoothed normals must point to the side the face is seen from, or walls go dark.
- `q.folk(p, a0, a1, ...)` in a `stop` entry puts people along the lay-by, also where a map jump puts the rider and the camera, and one of them then fills the picture. The jump spot is not at `a = 0` when the place has a `lihat` row: find the person with a probe (`site.stand` near `__g.camera.position`) and leave a gap there.
- In a hilly region most of the 289 ground tiles are drawn. `balikBukit` (`pacitan.js`), larger cliff chunks and fewer people brought Istano Basa Pagaruyung from 588 to about 420 draw calls. Measured on 2026-12-28 with no other load: views with 450 to 490 draw calls took 16 to 19 ms, `tugumalang` with 207 took 18 ms. Draw calls in that range are not what costs the time.

Tools
- A stub region for a ferry test needs `sea: true`, `cones: []`, `tone` and a `TITIK` line; without `cones` the crossing fails in the game with "L is not iterable" although the offline road check passes.
- In `jalan.mjs` a place with a `lihat` row prints the stand's position, not the road's.
- `lihat:<area>:e,n,m,deg` in `banyak.py`: the camera stands m metres from the point in compass direction deg. For a tunnel mouth or a harbour take the point 70 to 110 m along the side road (`a + u * 70` from `spurs` in `.work/offline/<id>/road.json`) and the direction opposite to its heading, or the camera stands in the trees.
- A tool call that times out keeps running in the background with its browser. Start long picture runs in the background and wait for them, or two browsers of one agent overlap and one page ends with "Target crashed".
- Coastlines for the world map: Overpass refuses one query for the whole box; `make_pulau.py` fetches it in tiles into a `--raw` folder and keeps them.

### Found while adding bike colours, modifications and motion blur

Paint
- A player bike is one mesh with one picture. Its painted panels are marked by alpha 0 in `COLOR_0`, the mark `fleet.js` uses for the tint of the traffic. `catMaterial` in `main.js` swaps colour, roughness and metalness there (uniforms `uCat`, `uCatRM`); with `uCat.w = 0` the bike keeps its livery. The race opponents and the other online riders have a pair of uniforms each (`rival()`), the look word `c` carries the colour (`kataCat`, `bacaCat`).
- `python -P tools/cat_motor.py --info <key>` lists what a model is made of, `--bagian` its connected parts per material, `--lihat` draws a rule in pink without writing, `--titik` names the triangle at a point of a view. No browser is needed to find a rule; look at the result in the game afterwards (`cek_modif.js` with `warna=kuning`), because the tool's pictures have no depth buffer.
- The tool writes a corner twice where painted and unpainted triangles share it, and notes that in the file (scene extras `cat`), so that every run starts from the unmarked model. The numbers of materials and parts in the rules depend on that: never mark a model by another tool.
- A scene with `front: 1` in its extras (NMax) has a second skin inside the first. The game draws front faces only; a preview that draws both looks grey.

Parts on the bike (`modif.js`)
- `makeMods(k, m, u)` measures each bike once into maps of 1 cm (the bike from the front and from above, the rider sitting, crouched and braking) and places every part from them. Filling the maps from the triangles takes under 0.1 s per bike; hundreds of raycasts took far longer. The first part chosen on a bike takes 50 to 80 ms for that reason, later ones up to 12 ms.
- What the maps cannot know is in the table `KOREKSI` there; `cocok()` switches a part off for a kind of bike. Look at a new bike with all parts on, also crouched (`tuck=1`), leaning (`condong=`), in first person and by night.
- The front plate is about 27 cm wide: a part beside it needs |x| of at least 0.17.
- A transparent double-sided material is drawn twice unless `forceSinglePass` is set. `soft()` of `tas.js` makes about 2,800 triangles per piece, too many for a flat part.
- The glow of a lamp is decided from the camera before the scene is drawn, and `draw()` sets the rider's visibility anew: a probe with its own camera must set it in `fleet.begin` as well as in `renderer.render` (`cek_modif.js` does). Six rows on one sheet crop the first person view; give it one view per sheet (`pandang=mata` with several bikes makes a grid).

Menus
- `select(el)` in `main.js` calls `el.onpick` when the arrows or the D-pad reach a button. The bike selection uses it to apply a choice at once; `choice(..., true)` does the same for its rows. `move()` leaves the walk through an open tab to `pilih.arah()`.
- The D-pad repeats only when the direction was still held in a picture after the step (`nav.n`). Without it a step that stops the picture for 0.4 s, such as the first build of a part, moved two buttons.
- The bike selection: `python tools/shot.py --port 8101 --place kelok --path "/?motor=cb&tekan=KeyC,ArrowDown,ArrowRight" --js @tools/cek_pilih.js` presses keys or the buttons of a stand-in gamepad (`pad3` = Y) and returns what is open and stored after each. `--w 740 --h 360` and `--w 390 --h 780` are the phone sizes to look at.

Motion blur and the picture
- three.js always asks for a canvas with alpha, whatever `alpha` says; a shader that writes alpha below 1 then lets the page show through and leaves holes in the photos (`toBlob`). `main.js` therefore makes the context itself, without alpha.
- The alpha of the scene target is 1 + brightness (`pasca.js`). A material with the define `SHARP` writes it negative: the motion blur leaves such pixels alone and does not count them in its taps. `main.js` sets the define on everything under `bikeRoot` and `riderRoot` (`tajam`). Every reader of the brightness takes `abs()`.
- A render target with `isXRRenderTarget = true` and `colorSpace: SRGBColorSpace` is drawn with the same shader programs as the screen (the count in `renderer.info.programs` does not change), so a picture can go to the screen or through the target from one frame to the next. With `UnsignedByteType` it needs `internalFormat: 'RGBA8'`: otherwise three.js r170 makes its multisample buffer linear and its texture sRGB, the resolve fails with GL error 1282 and the picture is black.
- `texture2D` inside a loop that not every pixel runs gives the warning X3595 on Windows; use `textureLod(t, uv, 0.)`.
- `python tools/shot.py --port 8101 --place suramadu --path "/?grafik=rendah&pandang=2&kmh=150" --js @tools/cek_blur.js` takes a picture at a set speed. It removes the traffic: a bike set to 150 km/h runs into it, and a fallen bike has no blur.
- With another agent's browser running, `frame ms` and `pasca.measure()` vary by 5 ms and more between runs. Compare two settings inside one probe, several times in turns, and take the middle value.

### Found while adding the Revo and the MX King

- The `susun` option of a `MODELS` entry in `tools/kendaraan.py` names a function that rebuilds the parts of one model before the usual steps; `lurus_revo` and `exciter` are the two examples. Nothing else in the tool changes for a difficult model.
- A model made by an AI generator (`revo`) is one connected skin without parts, and its wheels are about 1 cm out of round: cut them out and build tyres, rims, hubs and spokes in code (`wheel=r'^roda'` then turns only those). Lamps, exhaust and instruments may be missing or without colour and are built the same way.
- A model whose picture is only a chart of plain colours (`mxking`): split each part by the colour it points at and name the pieces `<part>_rrggbb`; the option `warna` then sets colour, roughness and metalness per piece, and the picture of the result is 1 kB.
- Give the painted panels a roughness and metalness pair of their own during the conversion. The rule in `tools/cat/<key>.json` then selects them by `kasar` and `logam` in one line and survives a new conversion; part numbers (`B(n)`, `K(n)`) do not.
- `thin()` runs as soon as the count of triangles is above `near`, and frays edges that were cut exactly. Set `near` just above the real count when the model is already small.
- `kendaraan.py` writes the model without paint marks: run `python -P tools/cat_motor.py <key>` after every conversion.
- `lengan.py` also writes `jk_coklat_<key>.bin`, `jk_kulit_<key>.bin` and `r_<key>.glb` when the source bike has them. The game loads none of them for a new bike: delete them. Its `--back` moves hands and feet with the body; add the same amount to the forward value of `--hand` and `--foot`.
- To repeat the two fits: `python -P tools/lengan.py cb125 revo --up 0.02 --back 0.06 --hand 0.027 -0.059 0.057 --foot 0 -0.095 0.02` and `python -P tools/lengan.py pulsar mxking --scale 0.94 --up 0.012 --back 0.07 --hand 0.008 0.021 0.096 --foot 0.004 0.006 0.07`.
- `HEAD` in `main.js` is the x and the height of the headlamp's glow: look at it from the front. A model with mirrors of its own needs no `MIRROR` entry. `dive` in `BIKES` also moves the top box forward.
- `server/stats_page.js` has a list of bike names of its own (`var BIKES`); it shows the key for a bike that is not in it, and changes only with a deploy of the Worker.
- `tools/cek_modif.js`: the first person view is right only as the single view or the first of the list. `tools/cek_pilih.js` returns the stored bike, which stays the old one until "Pilih" is pressed.
- `sed -i` in Git Bash turns a CRLF file into LF. Edit with Python and `newline=''`.
- Merging two agents that each add a bike: `tools/gabung.py` reports FAIL for every new line both sides put at the same place (a table row, a `MODELS` line, a function before `halus()`); those are placed by hand, each after the other agent's.

### Found while adding colours to the hand guards and the luggage

- The colour of a soft bag or a hand guard is set on the material, or in uniforms, when the part is fitted; no part is built again for a colour. `bags` in `main.js` is keyed by shape (`bentukTas`, `bentukSamping`), not by the stored key. A new colour is one entry in `KAIN` or `TERPAL` of `tas.js` plus its key in `BOXES` and `KINDS` (`boks.js`) or in `SIDES` (`samping.js`).
- In `modif.js` a metalness of -1, -2 or -3 in the corner attribute `rm` means "take colour, roughness and metalness from `uGuardW` and `uGuardRM`": the merged mesh of the guards is shared by all colours. The field is `warnaGuard` in the stored `modif` of a bike; a save without it shows black.
- Tail bags and side bags need materials of their own (`samping.js` clones those of `tas.js`). With a shared one the colour set last wins for both.
- The picture grade makes cloth brighter and more saturated than its hex value. Choose such colours clearly darker and greyer, and judge them in the game.
- Luggage and modifications are not part of the look that `rupa()` sends: other riders online see neither. A new key therefore never reaches an older player's game.
- A `.seg` row with `white-space: nowrap` sets the smallest width of its grid column: six or seven choices push it off a phone screen unless the column is `minmax(0, 1fr)` and the row may wrap. Check 740 x 360 and 390 x 780 with the longest row open, in English too.
- A row that hides through `.pU [hidden]` must get its `display` from a class. An id selector such as `#pWarna{display:flex}` outranks it and the row stays visible.
- `tools/cek_modif.js` takes `warnaguard=`, `boks=` and `samping=`; lists make a grid with one bike or one bike per value.

### Found in the audit of what a picture costs (2026-12-29)

Measured with `tools/cek_biaya.js` on the user's laptop (AMD Radeon integrated, 1920 x 1080, render scale 1), in ms per picture, when every level still had 4 samples (the numbers of today are in "Found while going from 4 samples to 2" below):

| Place | rendah | sedang | tinggi | plant cards in the chunks |
|---|---|---|---|---|
| `kelok` (forest road) | 20.3 | 27.2 | 29.6 | 150,685 |
| `kilometernol` (square) | 24.3 | 27.1 | 30.8 | 66,216 |
| `suramadu` (bridge, sea) | 20.1 | 22.7 | 26.3 | 45,805 |

- The game is bound by pixels, not by draw calls or triangles (150 to 330 calls, 225,000 to 340,000 triangles): render scale 0.75 takes 25 to 35 % off, 0.5 about half. No level reaches 16.7 ms at full size, so the loop in `main.js` lowers the render scale by itself (below 42 pictures a second, down to 0.6) and the browser stretches the canvas without sharpening.
- Multisampling is the dearest single thing: with the scene target of `sedang` at 4, 2 and 0 samples a picture took 26.4 to 26.9, 22.4 to 23.6 and 17.6 to 17.7 ms. 8 bit against half float made no difference that could be measured. The plant cards need the samples for `alphaToCoverage`.
- Bloom, colour grade and vignette together cost about 1 ms, the occlusion of `tinggi` 2 to 3 ms, redrawing the shadow map 0.3 to 1.2 ms, the plant cards 4 to 6 ms in the forest.
- Two runs of the same probe differ by up to 2 ms; a difference smaller than that is no result.

### Found while tuning colour and light by time of day

- `python tools/lembar_jam.py --port 8101 --out .work/shots --pre x_ kelok=@kelok kota=@<place>,jam=17:17.5:18 langit=@<place>,langit=cerah:senja:malam` makes one sheet of hours (or of the fixed skies of the menu) per place in one browser. It holds clouds, rain, mist and the drift of the clouds still, and prints the mean brightness and colour of every picture: two runs of one version differ by about 1 in 255, so the numbers of two versions compare directly.
- A low sun gives a flat road only about an eighth of its strength (7 degrees above the horizon). Raise `sun` and lower `exp` together for a golden hour, and lower `vs` (light through leaves) with them, or the plants turn neon.
- Tone mapping bleaches the colours of the sky. A weight per colour in `lapis` (three numbers in place of one, also allowed in a `WEATHER` row of `world.js`) has far more effect on a sky than `tint` or the grade.
- Headlamp, street lamps and lit windows are divided by the exposure: a lower `exp` at night darkens the world and leaves the lamps as they are.
- `sun` must be 0 on both sides of 5:39 and 18:21, where the one directional light changes between sun and moon.
- The split tone of `pasca.js` (`gelap`, `terang`, `batas` in `GRADE`, fifteen numbers per row through `atur()`) multiplies the dark and the light parts of the picture; pixels that shine by themselves are left out. Cool shadows need green at 1.0 (`[0.93, 1, 1.07]`): with less green the asphalt turns purple. `rendah` has no finishing of the colours, so the tables alone carry the mood there.
- The eye in a tunnel (`SILAU` and `mata()` in `pasca.js`) follows `inTunnel()`, not a measurement of the picture: a forest road (mean 95 of 255) and a road by the sea (135) differ so much at noon that a meter would either change the look the tables set or do nothing. `SILAU[0] = 0` switches it off. It does nothing at night, in a forest or in an underpass.
- Compare costs by measuring old and new back to back (a second worktree of the old commit on another port). A baseline from an hour earlier was off by 3 to 6 ms.
- With `MSYS_NO_PATHCONV=1`, Python cannot open `/d/...` paths: write `D:/...`.
- The pictures of chapter 4 of the developer notes are made again with `catatan.py` after any change of the tables; the city camera of `waktu_foto` is x 709, z 3428, 22 m above the road, looking south and 9 m down over 100 m, field of view 62, 16:10, without the bike.

### Found while going from 4 samples to 2 and adding the sharpening

- Every level draws the scene into a target with `SAMPEL` = 2 samples (`pasca.js`) and puts it on the screen in one last pass, which sharpens (`TAJAM`, `SHARPEN`). `rendah` uses an 8 bit target and the pass `mGerak`, the other levels `mOut`. The canvas has no samples of its own (`antialias: false` in `main.js`): whatever is drawn straight to the canvas has hard edges.
- Back to back at 1920 x 1080 and render scale 1, ms per picture with 4 samples and with 2 samples and sharpening:

| Place | rendah | sedang | tinggi |
|---|---|---|---|
| `kelok` | 19.7, 17.7 | 23.2, 19.2 | 25.6, 21.7 |
| `kilometernol` | 21.6, 21.7 | 25.7, 23.3 | 27.9, 25.4 |
| `suramadu` | 19.3, 19.4 | 22.8, 20.6 | 24.6, 22.3 |

- At `kelok` the render scale of `sedang` now stays at 1.0 where it fell to 0.85 before. `tinggi` sits near the limit of 42 pictures a second and settles anywhere between 0.74 and 1.0.
- The sharpening costs 0 to 0.3 ms. With a canvas without samples and a target with 2, the 8 bit target of `rendah` is 2 to 3 ms cheaper than a half float one; at 4 samples there was no difference.
- `alphaToCoverage` on the AMD chip fills in partial coverage with a pattern of dots, and with 2 samples every leaf had a row of dots along its edge. `vegU.uStep` (set from `SAMPEL`) rounds the alpha of a plant card to the steps the samples can show. A wider ramp at the edge made it worse.
- Sharpening pushes the half covered pixels of an edge back to full or empty and so takes the anti-aliasing away again. It fades out between a local contrast of 0.08 and 0.35 (the numbers inside `SHARPEN`); with 0.2 and 0.65 the rails and cables of Suramadu showed clear steps. They still show slightly more steps than with 4 samples, mostly at a low render scale.
- The far tree line shimmers more. The mean change between two pictures a quarter of a pixel apart went from 1.56 to 2.40 at render scale 1 and from 1.73 to 3.06 at 0.72; about half of that comes from the sharpening. The first two numbers of `TAJAM` (strength at full size and at render scale 0.6) are the place to turn it down.
- WebGL2 has no `textureGather`. An error in the shader of a finishing pass shows only in the console: the pass draws nothing, and `pasca.measure` still returns times that look right. Read the console before trusting a cost.
- The first level measured right after a teleport comes out 1 to 2 ms too slow: measure it last, or twice.
- To compare fine detail of two versions, hold `vegU.uTime` and the drift of the clouds still in a wrapper round `pasca.render`, and take the picture with the browser's screenshot, which includes its stretching of the canvas. Judge from crops at full size; a picture scaled down hides all of it.

### Found while adding haze on the side of the sun, lamp light on the road and rain rings

- A shader chunk can read the sun without any new uniform: in lit materials `directionalLights[ 0 ].direction` is the direction to the one sun or moon in view space, and its `color` times `toneMappingExposure` is its strength as the picture sees it (about 3 on a clear day, 0.5 under cloud or by moonlight, 0 at 5:39 and 18:21). Guard such code with `NUM_DIR_LIGHTS > 0 && defined( TONE_MAPPING ) && ( defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG ) )`: unlit and own shaders include the chunk too and have neither the light nor `vViewPosition`.
- Shaders of their own (plant cards, the far mountain ring) take the same haze from `vegU.uHz`, filled by `hazeSun()` of `awan.js` in `waktu.js`. The two strengths (0.2 and 0.15) stand in `SUNHAZE` of `awan.js`, in `veg.js` and in the mountain ring of `gunung/world.js`: change all three together. The far land of `lampung.js` and the dust of `sebar.js` do not have it.
- `awan.js` and `pasca.js` both rewrite `fog_fragment`, and `pasca.js` looks for a line that begins with `#endif`: indent every directive added to that chunk with a tab.
- In `hook()` of `../world.js` the text of `decl` stands before `NOISE`: a function declared there cannot call `h2` or `vn`. A change of the normal goes after `#include <normal_fragment_maps>`, in a wrapper round `onBeforeCompile` (`makeRoadMat`; `golf.js` copies that function from `roadMat()`).
- `fleet.sorot(m, z, w, l, r, g, b, a)` lays a patch of lamp light on the road, in screen values (0.1 is clearly seen at night); `draw()` does it for every vehicle within 80 m whose lamps are on. It is drawn flat in the plane of the vehicle, so keep patches short: a long one leaves the road on a crest.
- `traffic.fill` puts no vehicle within 45 m of the rider, so a sheet of `lembar_jam.py` with `mobil=` shows none nearby. `python tools/shot.py --port 8101 --place kelok --path "/?jam=21" --js @tools/cek_sorot.js` moves four to 13 to 48 m ahead and switches the rider's own lamp off (`G.padam`), which would outshine their light.
- The rain rings are drawn only while it rains (`shared.uRain`), in the puddles and within 24 m; `shared.uWet` stays for hours after the rain and must not drive anything that moves.
- Old and new back to back at `kelok`, 17:30, 1920 x 1080 (two runs each): `rendah` 18.8 and 19.0 against 19.8 and 19.8, `sedang` 22.4 and 21.3 against 20.8 and 22.9, `tinggi` 24.5 and 23.5 against 22.8 and 23.7 ms. Nothing above the 2 ms that two runs differ by.
- `shot.py` waits for `window.__g` and so cannot open the first small game; its page is `/jalan-desa/index.html` on the dev server, opened with a few lines of Playwright.
- A look at how another web game got its "photo" look (2026-12-30) found no photographs and no scans: noise textures, plants and a mountain ring rendered to pictures, one haze function for everything, a wet road and a colour grade. This game had all of that except the haze toward the sun.

### Found while removing the online limits and adding the leaderboard (2026-12-30)

- Online mode has no limit of riders or of time. The server still sends `max` (250) in the count and `ms` (a day) in `ok`, for game pages from before that: without `max` such a page shows "Online penuh (0/0)" and does not offer online mode. Do not remove them. What still bounds a day is `DAY_MESSAGES`.
- Who is still there is found by a Durable Object alarm (`alarm()` in `worker.js`): set when a rider goes online, set again only while a rider is online. The object may sleep with riders online, so a rider's last frame is noted in the socket's attachment (every 30 s); memory alone would give every rider a fresh start at each wake and the alarm would never find anybody.
- `ctx.getWebSocketAutoResponseTimestamp(ws)` gives the last `ping` of a page, also in `cf dev`. After the server closes a socket, `cf dev` leaves the line open: the server's `webSocketClose` runs, but a Node client stays at `readyState` 2 and never gets its close event. Test for `readyState >= 2`.
- `server/test.mjs` and `stats_test.mjs` each need a fresh server (new `--persist-to` folder) and different `--var` values, and they use up its day; never run two against one server. On Windows, stop `cf dev` by killing the tree of its first `node` process (`taskkill /PID <pid> /T /F`, the one whose command line has `cf" dev --`); killing the listener alone leaves the rest, a second server then starts on the same port without an error, and the persist folder cannot be deleted ("Device or resource busy").
- `tools/shot.py` starts a ride by itself, so it cannot show the menu flow. For menus, the name question or the statistics page, write a short Playwright script on its pattern in `.work/tmp` (log in to the statistics page with the key of `server/.dev.vars`); run Python with `PYTHONIOENCODING=utf-8` when it prints page text. The game reaches a local server with `?mp=ws://localhost:8787/touring-fun-mp/ws`.
- The statistics API sends the visits as lists (`last` in `stats.js`) and the page sorts, filters and pages them in the browser. A new column needs three places: that list, `COLS` and `visits()` in `stats_page.js`. The page's script sits in `String.raw`: no backticks and no `${` in it; non-ASCII characters are written as `\u` escapes.
- A new small screen of the game (like `papan`, the leaderboard) must be named in five places: the section in `index.html`, the list and the first button in `show()`, the Escape chain in the key handler (the gamepad's B goes through it), `diMenu`, and the CSS rule that centres `#kopi,#nama,#pasang,#papan`. `G.dari` is where the screen was opened from; a screen opened from another small screen must not overwrite it (`bukaNama('papan')`).
- The leaderboard counts a player's distance only from `st` messages, which the game sends every 180 s and not within 21 s of the last one: a test must ride for more than 21 s after the name was saved and then call `__g.net.kabari(true)`.
- The server runs on Workers Paid since 2026-12-30; the limits are in `server/cloudflare.config.ts` and the smaller defaults in the code fit the free plan (`server/README.md`). `npx cf accounts subscriptions get` shows the plan.
- What the Worker used: the owner's statistics API gives the server's own counters (`usage.messages`, `visits`, `writes`, `reads`). Cloudflare's side: `npx cf sql query "SELECT toStartOfHour(timestamp) AS h, count() AS n FROM events.durableObjectsInvocations WHERE scriptName = 'touring-fun-mp' AND invocationType = 'hibernation' GROUP BY h ORDER BY h LIMIT 100 FORMAT TSV" --time-since <ISO time>` in `server/`. `count()` agreed with the server's count of messages; `sum(sampleInterval)` was about 10 times larger and is not the number of messages. In this SQL, `ORDER BY` needs a `LIMIT`, `MAX` and `MIN` are `APPROX_MAX` and `APPROX_MIN`, and `DISTINCT` is refused. `cf billing usage query` answers 403 with the login of `cf`. What the bill is counted from, a day (duration in GB-s, rows read and written, stored bytes): Cloudflare's GraphQL analytics with the Wrangler login, `node tools/cf_do_usage.mjs "$APPDATA/xdg.config/.wrangler/config/default.toml" <from date> <to date>` with `CF_ACC` set to the account id (`npx wrangler whoami` first, it renews the token). The query must filter `accounts` by `accountTag`; without the filter it answers `not authorized for that account`. Its `requests` are incoming messages one by one; the bill counts 20 of them as one request. The daily statistics limits follow the plan (about 1.2 times a thirtieth of the rows included a month, user's rule of 2026-12-31); `DAY_MESSAGES` does not, see `server/README.md`. The statistics counters of the day survive a deploy.
- The owner's statistics page reads finished days from the table `harian` (one row a day) and counts players from `orang` (one row a player, first and last day); only today and yesterday are read visit by visit (`baca()` in `server/stats.js`, `server/README.md`, "Daily summaries"). A new number on the page must therefore go into three places: `catat()` (adds a visit to a day), the JSON `x` of `harian` written by `tutup()`, and `masuk()` in `baca()`; days summed before the change do not have it. A day is summed two days later; on a local server sample visits with `geser` reach finished days, which `lama()` notes so that the next read sums them again.
- To check a change of `baca()`: run the old `stats.js` on a `--persist-to` folder, fill it (`tools/stats_contoh.mjs`), save `/touring-fun/stats/api`, then run the new code on the same folder and compare the two answers field by field (lists of the charts as sets: equal counts come in another order). That also runs the path a live database takes on its first read. Check that the folder is empty first: `.work/tmp` keeps folders of earlier sessions. A page test uses up the 5 logins of 10 minutes; a restart of the local server clears them.
- A deploy of the Worker starts the object again: every socket closes (the game connects again by itself) and the day's message count goes back to its last saved value, at most 2,000 lower.

### Found while adding Tulungagung and overtaking traffic (2026-12-30)

- Map cells: columns 0 to 3 of rows 0 to 5 are all taken. A new region goes in row 6 (`tulungagung` is `[0, 6]`); the new row needed no code change.
- `potong: (e, n, side) => factor` in a region makes the land beside the road rise like a cut rock face (side -1 = left, 1 = right; without it nothing changes). Cover it with a mesh (`jurang` in `tulungagung.js`) and keep plants off through `petak`. The stock retaining wall and the roadside stalls skip such a stretch.
- To see the sea from the road, the land must fall right from the shoulder. A flat verge of 10 m hides it.
- `belah` with a half width below 7.4 and no openings gives a wider road without a median (the Jalur Lintas Selatan is 9.4 m of asphalt).
- `terr()` in node returns the raw land until `T.prepare(st)` has run.
- A `lihat` point on a slope lets the bike roll away: `cek_daerah` says `MOVED`. Put it on the level pad.
- `batu()` writes no `aT` values: with a `Bata`, fill `g.t` yourself after each call. `tebing()` and `pulau()` of `pacitan.js` take the bay function, the list of islets and the colours as parameters, for other coasts.
- `top:` in `banyak.py` misses ground tiles in regions that use `balikBukit`; make all tiles visible first.
- World map labels south of Java stand in three rows. To place one, change `TITIK` in the page and run the body of `cek_dunia.js` in a loop.
- The Java group of the map screen holds 18 areas in three rows of six; a 19th needs a fourth row or a third group.
- `cek_parkir.js` can take over ten minutes when another browser is running; limit `T.SITES` to the areas you changed.
- `cek_peta.js` on a local server reports `lowest` 713 against `panel` 680 at 1280 x 720, and the five areas of Sumatra as `missed`, also on the game as released: locally the online button reads "Online tidak tersedia di versi lokal" on three lines and pushes the last row of buttons down, and since the button "Peringkat" the probe's walk upward ends on "Buku perjalanan" and not on the groups. The groups are reached with up from the first row of areas. Compare with a run on the unchanged game before calling it a fault.
- Traffic overtakes (`traffic.js`, stages in `c.sl`: 1 signal, 2 out and past, 3 back in, 4 giving up). How bold it is comes from `galak(s)`: a value per region (toba 1, lampung 0.9, sumbar 0.85, aceh 0.65, sabang 0.5, any other region with `pulau: 'sumatera'` 0.8, everything else 0.35) times 0.3 + 0.7 x the traffic setting / 52. A new region of Sumatra gets its own value in that table. Bold regions also get more vehicles (33 instead of 22 in toba at "Ramai"), and trucks and buses outside the city are slower uphill, so that somebody is held up.
- Check traffic with `tools/cek_salip.js` (parameters in its header): `tindih`, `luar`, `median` and `tabrak` must be empty. `cek_putaran.js` empties `traffic.v` in every step, so it never tests traffic.
- Traffic without a browser: `traffic.js` runs in node with `tools/offline/hook.mjs` and a stub fleet (`{ T: { type: { l, w, moto } } }`). Ten game minutes take a few seconds, so many seeds can be tried; rare jams and overlaps showed only after 5 to 30 game minutes.
- `traffic.js` counts across the road in `x` (metres from the centre line to the vehicle's own left side, `d = -dir * x`). The rider's `x` is in the rider's own direction: negate it for a vehicle going the other way.
- In a probe, `b: 1` at standstill pushes the bike backwards into the road. To park it, set its position and `v = 0` in every step. A steering bot needs `x` = +k x (yaw - `head(s)`): positive `x` turns right and lowers `yaw`; with the wrong sign it drifts into the oncoming lane, which looks like a traffic fault.
- `Fleet.draw` drops vehicles more than 22 m behind the game's camera and more than 900 m away: a picture with a moved camera shows only vehicles near the rider. `g.step()` costs about 3 ms, `traffic.update` about 0.1 ms: to wait for a rare traffic scene, step only the traffic and then place the bike.
- The horn of other vehicles (`tin()` in `sound.js`) and their lamp flash (`kilat` in `Fleet.draw`, a brighter glow and no light) are started by `traffic.klakson` and `c.kilat`.
- The `#kopi` screen: its links are `a.sec` so that a gamepad reaches them, and each paragraph is one text node so that the dictionary of `bahasa.js` finds it. Before making the QR code of a new address, make the old one again and compare it with the path in `index.html`: an equal path proves the format.

### Found while adding the two Vespas (2026-12-30)

- Luggage is one choice for all bikes, so a bike that cannot carry a kind goes without it: `cocok()` in `modif.js` now also returns `boks` and `samping`, `fitBox()` in `main.js` obeys them, and the Bagasi tab of `pilih.js` says "Tidak muat di motor ini" in place of the row. A button there is dimmed, not disabled: a disabled one makes the gamepad walk overwrite the stored choice.
- New keys in `BIKES`: `jok` ([height, front edge, rear edge, tilt] of the place for a soft bag where the seat cannot be measured; the bag is made smaller only when it is longer than the place), `rakBoks` ([height, z] of a top box on a chrome carrier of its own, `pembawa()` in `boks.js`), `tunduk` (rad that the first person view looks further down, for a dial close to the rider).
- A Vespa has no tank: the tank bag row is a folding front rack with a bag (`rak()` in `modif.js`, the bikes in `VESPA`), named "Rak depan" in the tab.
- `tools/cat_motor.py` must be run again after every conversion with `tools/kendaraan.py`. `"gambar": 1` in `tools/cat/<key>.json` is for a bike whose creases are only painted: its panels get alpha 0.25 and `catMaterial` keeps the light and dark of the picture under the chosen colour.
- In `tools/lengan.py`, `--up` and `--back` also move hands and feet: subtract them in `--hand` and `--foot`. `--toe` turns the feet for a floor board. The two Vespas were fitted from the Vino: `python -P tools/lengan.py vino sprint --scale 0.96 --up 0.13 --back -0.05 --hand 0.01 -0.052 0.057 --foot 0.02 -0.1 -0.18 --toe 13` and `python -P tools/lengan.py vino ss180 --scale 0.96 --up 0.106 --hand 0.06 -0.08 -0.006 --foot 0.02 -0.108 -0.16 --toe 13`; afterwards delete `jk_coklat_*`, `jk_kulit_*` and `r_*` of the two keys.
- `thin()` in `kendaraan.py` removes small parts such as dial ticks unless the part carries the `S` flag.
- A low number in `cek_roda.js` does not prove that a wheel stands still: many-spoked or covered wheels score 0.01 to 0.1. Look at the picture.
- At Kilometer Nol every bike sinks about 2 cm into the plaza, so tyres look flat there. Judge tyres on a road.
- Hiding `bikeRoot` before `draw()` does not measure a bike's cost (the call counts do not change); count its visible meshes instead. `G.view` goes from 0 to 2; 3 throws "not iterable" every frame.
- Online friends see neither luggage nor modifications of any bike: `rupa()` does not send them. Showing them needs a change of the protocol for all bikes.
- `cek_putaran.js` has no bike parameter and `cek_sorot.js` only tests traffic lamps: for a lap on a given bike set `opt.bike` in a copy of the probe.
- The leaderboard has two lists, the day and the week from Monday (WIB): `papan()` in `server/stats.js` makes both from one pass over the visits of the week, and the answer to `top` carries the week under `w`, so that game pages from before it still read the day. In the game the two buttons of `#ppTab` choose between them (`papanW` in `main.js`). In `stats_test.mjs` a visit of another day is made with `&geser=<ms>` on the socket's address; every new visit there counts against `STATS_VISITS:6`, so a new one belongs before the test of that limit.

### Found while adding Danau Maninjau (2026-12-30)

- A region that hangs on one neighbour only gets its own two pairs at the end of `terrain.js`, after all the others, so that the older side roads stay where they are.
- 12 hairpins fit in a cell without `curam`: 11.1 km of road, grade 0.098, tightest radius 22 m, arms 47 m apart. `kelok(C, TIKUNG, nomor)` of `sumbar.js` puts a numbered board at each bend of a list; `paralayang(C, start)` and the rumah gadang parts are exported there too.
- Before setting `rotation.y` on a cloned mesh, set all three angles (`rotation.set(0, h, 0)`): the clone may come back with x = -PI, and a two-sided board then has its back turned over and stuck through the front.
- A small scattered thing of a region's own file: `tambahSebar(kind, [near builder, far builder], [metres near, metres far])` in `sebar.js`, called when the file is loaded. The monkeys of Kelok 44 are the macaque of `pangandaran.js` (`monyet`), instanced, two boxes when far: two draw calls at most, no measurable cost.
- A lake seen from a rim needs the far shore: the haze hides land beyond about 900 m. Draw a coarse copy of the ground as one mesh with `fog: false`, only while the camera is high, and pull its depth towards the camera in the vertex shader, or the real ground shows through (`maninjau.js`).
- A look-out needs the land in front to drop within about 5 m of the bike, or the lawn hides the view.
- `cek_salip.js` starts at the beginning of the region and covers only 2 to 3 km. Use `&s=` (the region's `st.b * 2` plus metres) to test a particular stretch such as a row of hairpins.
- World map dots need about 31 px between them: Maninjau's dot stands at longitude 99.93, not at its true 100.20, where it would cover the dot of Sumatera Barat.
- `sed -i` in Git Bash removes the CRLF line endings of a file. So does a Python script that inserts `\n` into a CRLF file: write `\r\n` there.
- A town in `towns` shapes the road of its region: taking one out changes the road hash, giving it another name does not. When the lake got its own region, the places Puncak Lawang and Kelok 44, the bend boards and the paragliders were taken out of Sumatera Barat (the user's decision), and its village at the lake was renamed, not removed. A place can be taken out of `places` without changing the road; take its line in `lihat`, its stop in the region file and its texts in `bahasa.js` with it.
- `curl -o /dev/null` fails under `MSYS_NO_PATHCONV=1` (the path is not translated), and a chain of commands joined with `&&` then stops without a word.

### Found while building the XSR 155 from photographs (2026-12-30)

- A bike without a free model can be built in code from two or three photographs (right side, front three-quarter, rear three-quarter): `tools/xsr.py` is the example. Lay a grid in metres over the side photo (scale from the wheelbase) and type the outlines; widths come from the slanted photos. It takes only small parts whole from a donor (`p_naked.glb`: levers, switches, grips, sprocket, caliper, tank cap) and saves with `save()` of `kendaraan.py`. Rebuild: `python -P tools/xsr.py`, then `python -P tools/cat_motor.py xsr`; two runs give identical files.
- Fit the camera of a slanted photo with `scipy` `least_squares` from about ten known points (bar ends, lamp, tyre contacts). The leftover errors show which part is misplaced.
- A small z-buffer preview in numpy draws a bike in about 2 s: most shape work needs no browser. Compare with the photo on one sheet, photo left and game right.
- Take donor parts whole, by `komp`. A cut by a box in space leaves black splinters that show in first person.
- `front: 1` in the scene extras makes the game draw front faces only: closed parts can be oriented by the sign of their volume, open rings (tyre walls) need a rule of their own.
- End turned outlines at radius 1e-9, not 0.0005, and drop triangles without area: this saves hundreds.
- `tail` in `BIKES` places the glow of the tail lamp and also the soft bag. With a lamp far behind the seat, set `tail` to the lamp and `rak` for the bag.
- A glossy dial face (roughness 0.22) turns white under the sky; 0.6 stays readable.
- `cek_modif.js` has no view from the front right or the rear left, and `boks=` and `samping=` take keys (`boks=hitam&samping=kain`): `boks=1` throws in `ragam`. In `cek_pilih.js`, left and right change the bike, up and down the kind.
- There is no list of files for offline play: `sw.js` keeps files as they are loaded. A new bike needs no entry there.
- A rider fitted from `naked`: `python -P tools/lengan.py naked xsr --up -0.004 --back 0.07 --hand 0.036 -0.03 0.05 --foot 0 -0.023 0.103`, then delete `jk_coklat_xsr.bin` and `jk_kulit_xsr.bin`.
- When the main folder moved on during a job, `git apply` refuses the whole patch for one long line: apply with `--exclude=<file>` and place that line by hand (`var BIKES` in `server/stats_page.js`).

### Found while adding the racing exhaust, the two-stroke voice and the sound of traffic (2026-12-30)

The exhaust (`modif.js`)
- The stored choice is `knalpot` (`standar` or `racing`) in the `modif` of each bike. A bike offers it only when it has a row in `DUDUK`: a new bike needs one, and until then its Modifikasi tab shows no Knalpot row.
- A row of `DUDUK` holds the link pipe, the clamp, the can and its hanger, and `potong`: points `[x, y, z, limit]`. The connected part of the bike nearest to a point loses its triangles that lie wholly behind `z = limit`; wheel triangles (`_wheel` above 0) are never dropped. A box or cylinder in space takes bolts, brake parts and pieces of the swingarm with it. `potong` works by position: check it again after a new conversion of the model.
- `tanpaKnalpot(k, g)` returns a second geometry that shares the corner buffers and has its own index. The loaded geometry is never changed: race opponents and online riders draw the same buffers, and `makeMods` measures the whole bike (`utuhnya` in `fitMods`).
- After removing a silencer look for bolts of its heat shield left floating (Pulsar and R15 had them), and at the rider's right heel (R15: 13 mm).
- The exhaust stays on at the circuits, where `fitMods` switches the other parts off. `racing` in `main.js` is set there before anything else and goes to `audio.update` in the bike object.
- `tools/cat_motor.py` can be imported (`Motor(k)`): its connected parts name a stock silencer exactly. `cek_modif.js` takes `knalpot=racing`, `condong=maks` (the bike's own `maxLean`) and the views `pipa`, `pipa2` to `pipa7`; with `condong` the bike moves between pictures, so the backgrounds differ.
- Lean check: for the lowest outer point of the can, y / |x| divided by tan(`maxLean`) must be above 1. On NMax, PCX and Skywave the stock header pipe is already below that.
- In the bike selection the lower half of the bike is behind the rows on a phone: a part low on the bike needs the camera aimed lower (the Knalpot row turns it to the right rear).
- The helper scripts of this job are not in git: `.work/alat/knalpot` (`uji.py` draws bike, rider and exhaust without a browser and prints clearances and lean, `biji.py` makes the `potong` points, `jepret.py` puts the hanger bolt on the nearest surface; they hold the paths of the worktree they were written in).

Sound (`sound.js`)
- `shot.py` starts the game muted, so `audio.ctx` does not exist. In a probe: `opt.mute = false`, `audio.setVolume(0.6)`, `audio.start()`, `await audio.ready`, `audio.wake()`. `?motor=` is read only by `cek_modif.js`; elsewhere use `await __g.setBike(k)`.
- Sound can be rendered faster than real time and measured: replace `window.AudioContext` by a function that returns an `OfflineAudioContext` and call `update()` 60 times a second through `suspend()` and `resume()` (`.work/alat/suara/alat.py`, not in git). With `Math.random` seeded two versions can be compared sample by sample; discard the first render of a page, because loading the modules uses up random numbers.
- The `rpm` values in `engine.json` are those of a single-cylinder four-stroke (firing = rpm / 120). A two-stroke needs about twice the `pitch`, a four-cylinder car about four times.
- The engine runs `eng -> gate -> rongga -> master`; both added nodes are neutral on a standard four-stroke. `cincin` in `BIKES` is a factor on the ring frequency of a two-stroke. If its idle pops too much, lower the factors in `pukul` and `goyang`.
- Traffic has a pool of four voices of its own (`this.jalur`), made on first use; `rivals([])`, called every frame outside a race, does not touch it. A voice stays with its vehicle and fades for 0.45 s before it moves on. Its loudness is `this.lalin.gain`. Count the live ones in a probe with `audio.jalur.filter((v) => v.o && !v.sisa).length`.
- `dekat` is already a name in `main.js`: run `node --check` before starting the browser, a duplicate name costs a full load timeout.
- A Python replacement that turns `\n` into `\r\n` twice leaves `\r\r\n`. `node --check` does not notice; `git ls-files --eol` shows `w/-text`.
- On a phone the keyboard covers the lower half of the screen and the page is not made smaller for it: a screen with a text field stands at the top (`body.touch #nama` in `index.html`).
- Recorded engine loops (2026-12-30): a two-stroke bike (`tak: 2`, sound keys in `rekam`) plays `assets/sound/duatak.wav`, and a four-stroke with a racing exhaust plays `balap.wav`. Each set is fetched when such a bike is first shown with sound on (`muat()` in `sound.js`); until it arrives, and offline, the earlier synthetic voice plays. `audio.pakai` names the set in use (`''` is the standard one). The scripts that cut the loops from the recordings are not in the repository.
- Loops cut from a recording of falling revs pulse at the loop rate, because the tone drifts inside the loop. Build each loop from its mean firing cycle plus the differences from cycle to cycle.
- Matching a bass-heavy recording to another by dBA lets its peaks grow: also sweep slowly at full throttle and read the peak, not only the loudness table.
- In a Playwright script `time.sleep` stops route handlers from running; use `page.wait_for_timeout`.
- There is no ffmpeg on the user's machine: an MP3 is decoded with `decodeAudioData` in the headless browser.
- A probe that returns an emoji or other non-ASCII text crashes `tools/shot.py` at its `print` (cp1252) before the picture is saved: set `PYTHONIOENCODING=utf-8`.
- In a menu, left and right only reach a button whose centre is within 0.6 of a button height of the selected one. A button that stands alone in a corner (`#kopiGo`, `#bhs`) needs its own line in `move()` in `main.js`, in both directions.
- The leaderboard rows are `[name, metres, bike]`. The game page and the Worker are deployed separately, so each must accept the other's older form: the game shows no bike when the third value is missing or not a key of `BIKES`.
- The live websocket refuses a connection without the game's `Origin` header (it closes with 1006); a check from outside sends `Origin: https://vmasdani.my.id`.
- `DUDUK.xsr.potong` in `modif.js` has one point per loose part of the stock silencer (46 dots on its heat shield). If `tools/xsr.py` builds the model again, check that row again.

### Found while building the CBR250R from photographs (2026-12-30)

- `tools/cbr.py` is the second bike built from photographs (six of them, key `cbr`), and the example for a bike with a full fairing and a livery. Rebuild: `python -P tools/cbr.py`, then `python -P tools/cat_motor.py cbr`; `--potong` prints the cut points for `DUDUK.cbr.potong` in `modif.js`, `--daftar` the triangles per part.
- Solve the cameras of all photographs together from landmarks that exist on both sides of the bike (33 points, errors of 1 to 3 px): this gives positions in metres and a numpy preview from the same viewpoints as the photos, and saves many browser runs. The scripts of that job are `ba.py`, `foto.py` and `banding.py` in `.work/tmp/cbr` (not in the repository).
- A livery is a projection from the side into the picture. Only painted parts may use it; every other part needs the plain white spot of the picture, or it shows pieces of the tyre tread.
- The livery shows only while no colour is chosen (`uCat.w = 0`). A chosen colour covers every painted panel: do not set `"gambar": 1` for such a bike, or the bands stay visible under the colour.
- The height in `HEAD` decides whether the headlamp glow washes out the front plate: 0.806 did, 0.812 with the two lamps further apart did not.
- A new faired bike needs `tunduk` in `BIKES` and a tank bag row in `modif.js`. Compare `pandang=mata&tuck=1` with the R3 early. `cocok()` already switches the touring screen and the hand guards off for the kind `fairing`.
- A rider fitted from `r3`: `python -P tools/lengan.py r3 cbr --up 0.012 --back 0.02 --hand -0.008 0.031 -0.061 --foot 0.008 -0.002 0.049`, then delete `jk_coklat_cbr.bin`, `jk_kulit_cbr.bin` and `r_cbr.glb`.
- `cek_pilih.js` with its 250 ms per key skips a bike that is still loading (it went from `r15` to `r3`): use `jeda=2500` before calling it a fault of the menu.
- One run of `shot.py` takes 40 to 60 s: more than two in one command pass the 120 s limit. Run them in the background.
- Nothing in the game turns the fork or the bars of any bike: there is nothing to check there.
- The user found the first model "too smooth" and its tank "too round". A flat-sided part needs few rings and narrow bevels: normals are weighted by area, so many rings or a wide rounded edge turn it back into a dome. A 7 mm bevel between large faces reads as a crisp edge.
- Wear at no cost per picture: patches for plastic, seat, tyre wall, brushed steel and bare metal in the empty parts of the one picture (78 kB became 183 kB), each unpainted part projected onto its patch at its own place so that left and right differ, plus dust, rubbed edges and uneven gloss in the colour and roughness of the corners. The picture can only darken: divide a part's colour by the mean brightness of its patch (corner colours are floats, above 1 is fine). Vary the corner colours only after `halus()` of `tools/xsr.py`, which groups by exact colour. Judge dust in the game: the numpy preview shows it far dirtier.
- Under a chosen colour the painted panels are clean: the paint replaces the picture there. The dust on the lower fairing exists only in the bike's own livery. `catMaterial` was not changed.
- Replacing `window.fetch` in a probe does not swap a model; put the other file in place for one run. `banding.py` of that job always writes the same file names: copy old sheets away before the next round.
- Known weak points left: the tail lamp is too wide and blunt, the screen nearly opaque, the knee pad has no facet, and in the riding view the rider hides most of the wear.

### Found while adding the female rider and the passenger (2026-12-30)

- A new bike needs a row in `DUDUK` of `bonceng.js` (`jok` seat under the hips, `kaki` foot rest, `tangan` what the hand holds, optional `pijak` for pegs built in code); without one the menu says "Motor ini tanpa jok penumpang". Measure seat and tail from the bike's corners (highest y per 5 cm of z, in the middle and at |x| 0.09 to 0.17), start from a bike of the same kind, then look at `cek_modif.js` with `bonceng=pria&pandang=dua,dua4,tangan,tangan2,injak,injak2,dua2,punggung,dua3`. `kurir` has a saddle for one and no row.
- Probes: `tools/cek_awak.js` shows man, woman and woman with headscarf side by side; `tools/cek_modif.js` takes `diri`, `bonceng`, `helmb`, `ayun` (-1 to 1, thrown back or forward), `turun=1` (both on foot). A wrong `boks` key makes `fitBox` throw; the keys are in `BOXES` of `boks.js`.
- The woman is made in code when first chosen, once per bike and kind (75 to 250 ms); the man's geometry is shared with opponents and online riders and is only read. The seated riders share the picture layout of pedestrian model 2: matching uv corners and a rigid fit that drops outliers give every body part's place and turn in each shape. The hips have no usable matches; they come from the two thigh joints and the chest.
- Hair and headscarf are part of the rider's geometry (no draw call). Their colour is the corner colour over the white pixel of the picture at uv (0.25, 0.75), with alpha 1 so that the helmet tint skips them. In first person the shader drops everything at that pixel.
- A jacket has a lining: about 40 % of its corners face inward. Drop those before using it as a surface. Clearing hair or cloth from the jacket must be done in every shape, not only the resting one, or the collar comes through in the crouch. The back of the helmet has a hollow at standing height 1.55 to 1.65 m: what is tucked in stays in front of z = -0.09 there.
- The passenger is pedestrian model 2 with the helmet, drawn as one instanced mesh with its own picture of bone matrices: three rows per bike (back, rest, forward), blended by the shader of `people.js`, so nothing is worked out per frame. Joint places were solved from the clips; arms and legs are two-bone chains. The right-side bones of that figure are mirrored in x. Its clothes are the walker's picture (`people.diri.material.map` from `pakaian()`); `Image.onload` of that picture belongs to `pakaian()`, so listen with `addEventListener('load')`.
- With a passenger a soft bag on the seat is not drawn (the stored choice stays), a top box moves back to clear the passenger's back (`batasBoks`), and side cases move back 5 cm on some bikes (`mundurSamping`). `fitBox()` returns early in several places: a line added low in it may never run without a top box.
- The passenger leans forward towards the rider (user's wish, 2026-12-31: leaning back with a gap looked wrong). `baris()` takes the lean of the row (`condong`, -0.14 without it) only as far as the helmet stays 4 cm behind the rider's (`helm`, the back of the rider's helmet, measured by `tools/cek_kepala.js` with `shot.py --js @tools/cek_kepala.js`: the rider is a posed mesh without bones, so it reads the vertices). Where the rail is then out of reach, a row with `condong` (sport bikes) puts the fists on the thighs; the others sit up until the hands reach. A new bike needs `helm` too, or the helmets can meet.
- No passenger in the race suit, in the bike selection, or on a bike without a row. On foot the passenger stands on the right of the parked bike.
- The look of online mode now has eight keys (`o` holds rider, passenger and the passenger's helmet, as `wp.merah`); the server passes no more than eight. A ninth value has to share a key.
- `sosokBerdiri()` returns a new geometry on every call: keep it. The size of a woman (`SKALA`) is not in the geometry; it goes into the instance matrix.
- A whole file shown as changed by `git diff` means a stray `\r\r\n` somewhere: Git then takes the file as binary. `git ls-files --eol` shows `w/-text`.
- With the gamepad the option rows of the start menu are reached by going up from "Berangkat"; going down leads to the corner buttons.
- Another session may be merging into the main folder at the same time (here: the CBR, a minute before this merge). Never copy an agent's file over a file of the main folder, even right after checking it: merge every shared file with `tools/gabung.py` against the base saved when the worktree was made, and compare the result with `git diff`. Where both agents filled a stub side by side, `gabung.py` reports FAIL and the block is moved by hand.

### Found while building the Satria F150 and the Norton ES2 from photographs, with wear (2026-12-30)

- Licences: a Sketchfab model labelled "Standard" or "Free Standard" may not be put where others can download the file (clause 2.2 b and h on `https://sketchfab.com/licenses`; the page answers curl with an empty 202 and opens only in a browser), so it cannot be used, also not as a base to reshape. RenderHub's free models are "editorial use only". The base for a bike of a kind the game already has is the game's own CC BY bike (`mxking` for the Satria).
- Reference photographs: Wikimedia Commons has studio side views of many old bikes by year (`action=query&generator=search&gsrnamespace=6`; it refuses after a few quick requests, wait 20 s). A dealer's walkaround set gives every angle of one bike. Image search works only in a real browser; scraped result pages return unrelated pictures.
- Scale the side photo from the hub and the tyre radius, not from the ground contact (the tyre is squashed there). A side photo has perspective: correct each reading for its distance from the centre plane, or outer parts come out several centimetres off. Fit the cameras of all slanted photos together with shared unknown widths, and use the fitted camera in the game for the comparison sheet.
- A new bike script can import its building blocks from `tools/xsr.py`. `donor()` reads corner colours only: donor parts come out white unless given `mat=`.
- `maxLean` from the model: the smallest y / |x| over the parts that are not wheels, then arctan (the Norton's silencer touches at 0.757, so it got 0.72).
- `potong` in `DUDUK` takes the part with the nearest corner, not the nearest face, and corners are welded at 0.5 mm: pick points on corners far from other parts and look at `pandang=pipa3,pipa4,pipa6` for leftovers.
- Wear on a bike built in code costs no draw call and no triangle: broad wear (rust, soot, dust, heat colours, faded plastic) goes into the corner colours, roughness and metalness, fine wear (scratches, specks, chips) into free areas of the bike's one picture. Do it after `halus()`, which groups corners by finish. The colour menu finds paint by roughness and metalness: do not change those on the paint.
- The picture multiplies the corner colour, so it can only darken: for light marks on dark paint brighten the corner colour and darken the picture by the same factor. Pad each painted area with its own edge colour, keep every triangle inside one area, and remember that bike pictures do not repeat.
- `"gambar": 2` in `tools/cat/<key>.json` (paint mark alpha 0.4): the chosen colour is multiplied by the picture alone, where a linear brightness of 0.25 means no change, so scratches stay under any colour (`catMaterial` in `main.js`; marks 0 and 0.25 behave as before). The shader reads `sampledDiffuseColor`: every bike needs its `p_<key>.jpg`.
- The numpy preview shows wear much stronger than the game does: judge its strength in the game only.
- Before and after in one browser session: load the old model under a second name, or let Playwright serve the old `p_<key>` files through `page.route`.
- With several agents and the limit of three headless browsers, separate `shot.py` runs starve: use one browser session that works through a list of jobs, and check for a free place every 3 s.
- `tools/gabung_daerah.py <name>` also merges a bike agent's worktree: it places the inserted lines and lists the replaced ones (`siluet.js`, `var BIKES` in `server/stats_page.js`), which are then done by hand.

### Found while adding the loading steps, the recovery from a lost graphics context and the two-stroke mix (2026-12-30)

Loading (`muat.js`)
- `muat.js` is the script of the page and starts `main.js`. It holds every loading text, the bar (`garap(step)`, `satu(kind)`, `selesai()`) and the text on the black `#fade` and in the tunnel (`tirai()`, `tahap()`). The bar moves by `transform`: nothing sets `#bar` `style.width`. After `selesai()` it never writes to `#lMsg` again, so later notices there are safe.
- A region is built in named steps: `Site.build()` runs the generator `*tahap()`, and `siapkan(st)` in `main.js` awaits it with a frame between steps before `put()`. The file counts of the bar (12 textures, 36 vehicles and so on) are fixed numbers in `muat.js`.
- The second line of the first loading screen (`#lUnduh`, `#pUnduh` on the portrait screen) counts the megabytes that came over the network: the sum of `transferSize` of the resource entries, which is 0 for a file out of the browser's store, so a later visit shows no line. `KIRA` in `muat.js` is what a first visit fetches until the menu: 56 MB in 265 files on 2026-12-31 (the whole published game is 321 MB, of which 224 MB are bikes and riders that are fetched when chosen; a second visit fetches nothing). Measure it on the published site with `python tools/cek_unduh.py <address>`: a local server sends the files unpacked, about 93 MB. The bar itself still moves by files and steps, not by bytes.
- A CSS transition started just before a long block is never drawn: wait for a frame first. Only animations of `transform` and `opacity` keep moving while the page is blocked.
- Compiling shaders in the first render blocks the whole browser, CSS animations included. `renderer.compile()` followed by polling `renderer.info.programs[i].isReady()` does not (`siapkanWarna()` in `main.js`).
- Playwright's screencast (`Page.startScreencast`) shows what is really on the screen while the page is blocked.
- `kabar`, `langkah` and `areaAt` are already names in `main.js`.
- `prepare(st)` in `terrain.js` is the slow part of a first visit: with the processor slowed four times it took 104 s for Sumatera Barat and 31 s for Bali, against 6 s for Bromo.

A lost graphics context (`hilang()` and `pulihkan()` in `main.js`)
- A white canvas with the browser's sad face in its corner and only the HUD left is a lost WebGL context: the phone ran out of graphics memory. three.js gets the context back in a test, but everything drawn into a texture once stays lost (the rider turns black, signs lose their writing), so the game loads again instead and returns to the same place (`pulih` in the store: road position, direction, time, count). The second loss within ten minutes while the page was in view stores `grafik: 'ringan'`; after the fourth the page waits for a tap.
- To test: `__g.renderer.forceContextLoss()` in a probe (`.work/tmp/putih/pulih.py` is not in git). In headless Brave the lost canvas is black, on Android it is white.
- Graphics memory is nearly all textures: 109 to 117 uploaded at `kelok` and `kilometernol`, 178 to 261 reachable from the scene with about 900 MB as RGBA with mipmaps (a 2048 x 2048 model picture is 21 MB), against 16 MB for the shadow map and 9 MB for the finishing targets.
- A toast set while the menu is shown is not seen: queue it in `kabar`, which the loop shows when the ride is on the screen.

Sound
- The two highest open-throttle loops of `duatak.wav` hold nothing below 300 Hz and nothing above 3 kHz. Played alone they are a buzz without the beat of the firing, so the open set never gets more than half of the mix (`* 0.5` in the two-stroke branch of `update()` in `sound.js`).
- An offline render page needs the import map of `index.html`: `sound.js` imports `suasana.js`, which imports `terrain.js` and three.js.
- A Playwright route handler is called with `(route, request)`: a lambda that keeps a loop value in a default argument needs a second positional argument before it, or the request lands in it and the run hangs without an error.

### Found while adding the X-ADV, the SR GT 200, the ZX-6R and the Mio Sporty (2026-12-30)

Looking for a model
- Texture names like `texture_pbr_20250901_*.png` with one material and one `Geometry` mean a model made by an AI generator (the X-ADV 2025 on Sketchfab, 1.5 million triangles). `lihat_sf.py` shows both before anything is downloaded.
- Two uploads by different users with the same triangle count (the ZX-6R: one "CC Attribution", one "Free Standard", both 335,509) are copies of something else. With an uploader whose other models are cars of known games, the label means nothing: build from photographs.
- `license.txt` in the download names the author by account name, which can differ from the name shown on the page (`joaobernardo31235`, shown as "model prisma ou nomad"). Credit both.

Converting a downloaded bike (`xadv`, function `xadv()` in `tools/kendaraan.py`)
- Rebuild: `python -P tools/kendaraan.py p_xadv`, `python -P tools/cat_motor.py xadv`, `python -P tools/lengan.py skywave xadv --up 0.165 --back 0.03 --hand 0.02 0.035 -0.08 --foot 0 -0.1 0.0`. Check `DUDUK.xadv.potong` after every rebuild: it works by position.
- A file can lack nearly all its colours (materials without `baseColorFactor`, pictures of 4 x 4 pixels) and still look right in the Sketchfab viewer in places. Draw each part in a colour of its own in a small z-buffer preview first, then give finishes in a `susun` function.
- Two thin parts with the same box are a doubled decal and flicker: drop one. Raised lettering is found as small connected pieces at a tolerance of 0.0002; a joined word can be larger than its letters.
- `thin()` eats wire spokes: rebuild each as a three-sided bar with the `S` flag (`spokes=2` still finds them). `wheel='auto'` with `spokes=2` misses loose tread blocks: name the tyre parts `roda_...` and use `wheel=r'^roda_'`.
- `gears: 6` for a dual-clutch scooter: `cvt` only glides the revs and shows "D"; with gears the revs step and the dial shows the gear.
- A bike with hand guards and lamps of its own is taken out in `cocok()` of `modif.js` by its key.
- `python -P` also removes the script's own folder from the path: scratch scripts need `sys.path.insert`.

Building from photographs (`tools/srgt.py`, `tools/zx6r.py`)
- Rebuild: `python -P tools/srgt.py`, `python -P tools/cat_motor.py srgt`, `python -P tools/lengan.py pcx srgt --up 0.06 --hand 0.005 -0.01 -0.02 --foot 0.032 -0.013 -0.125 --toe 12`; `python -P tools/zx6r.py` (`--potong` prints the exhaust points, `--miring` the parts that touch down first), `python -P tools/cat_motor.py zx6r`, `python -P tools/lengan.py r3 zx6r --up 0.036 --back 0.0 --hand 0.015 -0.101 0.015 --foot 0.035 -0.004 -0.08`. After `lengan.py` delete `jk_coklat_<key>.bin`, `jk_kulit_<key>.bin` and `r_<key>.glb`. `srgt.py` imports `xsr.py` and `satria.py`; its donor parts (grips, switches, levers of the X-ADV) are kept in `tools/srgt_donor.npz`, so it needs no download.
- The Mio Sporty (`tools/mio.py`, key `mio`) takes engine, fan housing, air box, swing plate, rear shock, stand, grips, switches and levers from the Vino; the Vino's round body and 10-inch wheels fit nothing else. Rebuild: `python -P tools/mio.py`, `python -P tools/cat_motor.py mio`, `python -P tools/lengan.py vino mio --scale 0.98 --up 0.022 --hand 0.030 -0.022 -0.022 --foot 0.020 -0.008 -0.125 --toe 9`.
- Never run a bike's build script with `--help`: it ignores the flag and rebuilds the model. `--potong` and `--daftar` also rewrite the model without paint marks: run `cat_motor.py` after every run of a builder.
- Wear projected with one axis per part leaves long streaks on curved panels: choose the axis per face and split the corners where it changes (2,200 more corners on the Mio, no triangles).
- A body panel with one crease looks crisp as two flat slopes meeting at a fold line; a smooth curve through three widths gives blotchy highlights.
- Set `tunduk` of a scooter with the rider visible: too low cuts off the dial, too high shows the jacket.
- Wikimedia Commons has no photographs of some local bikes (Mio Sporty): sales listings give the best walkaround views.
- Folded plastic: `lipat()` in `srgt.py` builds a panel from named corner points and lists of faces, with narrow broken edges, a rim and a lining. Orient faces through their neighbours; deciding each face alone by an inner point fails on concave panels.
- A face with more than three corners is rarely flat and its triangles show as facets: `RATA` in `srgt.py` blends each corner's normal 70 % towards the normal of the whole face after `halus()`.
- A sharp tank needs its shoulder bend above the 42 degree smoothing limit, with a hollow below it for the knee.
- The bike material is opaque. A clear screen is a rim and a dark foot in the model plus a pane listed in `KACA_ASLI` of `modif.js` (one draw call, the player's bike only; opponents and online riders show no pane).
- A side projection of a livery smears on a nose that faces forward: give the nose a front projection in a free corner of the picture (`uvmuka` in `zx6r.py`). A panel floated 1 cm over a curved one pokes through as spikes: draw small vents in the picture (they vanish under a chosen colour).
- A livery is drawn anew, not traced from the maker's graphic, and carries no words.
- Wear tuned for a metal bike turns a mostly black plastic one grey: lower the contrast of the general patch (power 0.6) and halve the dust.
- `tail` in `BIKES` is also where the tail lamp glows: use the lamp's height, not the grab rail's or the tip of the tail. Put the front plate below and ahead of the lamps, or the glow covers its text.
- `potong` points: take the corner of the part that is farthest from all other parts, and make them anew after every change to the exhaust.
- `cek_roda.js` gives low shares (0.05 to 0.12) on a scooter whose belt case covers the wheel: judge by the difference picture. In `cek_modif.js` luggage and passenger stay stored from one job to the next within one browser session: set or clear them in each job.

Merging
- `tools/gabung_daerah.py <name> <flat folder>` takes the base files by file name only: copy the saved base into one flat folder first. It skips untracked files that the main folder already has (`bonceng.js` before its first commit): place those lines by hand.
- An agent can leave bare LF on the lines it added to a CRLF file (`modif.js` of the ZX-6R job). The tool then reports an insert before an empty line that it cannot place. Read the worktree file with `replace('\r\n', '\n')`, and count CRLF and bare LF in every merged file afterwards.

### Found while adding "Ultra ringan", the knob table and the texture cap for phones (2026-12-31)

- `hemat.js` holds what a picture costs as knobs: `DASAR` (the game on a desktop), `PONSEL` (laid over it on a phone, at every level: smaller textures), `RINGAN` (laid over both for the level "Ultra ringan") and `H`, the values in force. They are read once when the page loads and never change: some are written into shaders or set the number of lights. So "Ultra ringan" is taken up or left with a reload (`pilihGrafik`, `muatUlang` in `main.js`; the rider comes back at the same place through `pulih`), and the other three levels switch live as before.
- Every knob can be turned alone by the address, at any level: `?hemat=bayangan:0,tekstur:512`. The words `ringan`, `ponsel` and `dasar` in that list force a whole table for that load (`dasar` = the desktop values, also on a phone); nothing is stored. A new knob goes into `DASAR` with today's value first.
- A phone is what the touch controls call one: `(pointer: coarse)`, or touch points with a mobile browser name. Tablets count as phones.
- `tekstur.js` shrinks pictures before they are uploaded, for both image loaders of three.js: Chrome loads the pictures inside GLB files through `ImageBitmapLoader`, not `ImageLoader`. Canvas textures are wrapped in `atlas()` or `papan()` (sheets with writing keep more). A bike to ride (`p_*.jpg`) has its own cap `motor`: at 512 its lettering and dials blur.
- Graphics memory uploaded at `kelok` in a phone-sized window: 896 MB before, about 300 MB with the phone table, 171 MB at "Ultra ringan". After riding through five stops: 1,228, 546 and 385 MB. The game keeps the last two regions; photographs of models stay for the whole session, and geometry (about 170 MB) is the largest part that is left.
- One knob alone at 1920 x 1080, ms per picture at `kelok`, `suramadu`, `kilometernol` (baseline 19.3, 21.0, 23.1): no shadows 2.4, 4.8, 3.4; straight to the canvas without samples 4.9, 4.0, 3.9; anisotropy 2 instead of 16 1.9, 1.6, 1.2; no sky reflections 1.4, 1.7, 1.0; plant groups outside the view not drawn 1.8, 0.9, 0.8; far plants at 40 % 1.3, 0.2, none. The whole level: 9 to 10 ms left.
- Measure: `python tools/shot.py --port 8101 --place kelok --w 1920 --h 1080 --path "/?jam=10&hemat=ringan" --init tools/cek_memori.js --js @tools/cek_ringan.js --load 150 --wait 2`. `cek_memori.js` must load before the game (`--init`): it listens to the real WebGL uploads. It does not count the canvas, the shaders or the 2D canvases of the map.
- The level is chosen by itself (`ukurGrafik`): the fastest single picture at render scale 0.75, "Ultra ringan" above 24 ms, with two more rounds a second apart before deciding. An average is useless on a busy machine. It runs at a first start, and once for a player who has `rendah` stored (`grafikUkur` marks that it was done).
- Thinned plants shrink away between `dekat` and 1.4 times that. At 45 m the player saw trees grow while riding up to them; "Ultra ringan" now thins from 160 m. The time per picture is the same at 45, 120, 160 and 200 m (most of what goes stands farther off); with no thinning at all it is about 1 ms more at `kelok`.
- `veg.js` read the plant atlas by a fixed size of 4096 x 2048; it now follows the size of the picture.
- `tools/gabung.py` fails on a change that adds whole lines next to lines the other side also added (import lines), and on a change that wraps existing words in braces: place those by hand and compare word counts of (branch minus base) with (merged minus before).

### Found while adding six bikes and the electric voice (2026-12-31)

The electric voice (`sound.js`)
- Every key in `JENIS.listrik` of `siluet.js` gets `listrik: true` in its `BIKES` row (a loop in `main.js`), and `update()` then plays `listrik()` in place of the engine: silent at a standstill, a whistle whose pitch follows road speed alone (1500 Hz times the optional `siul` of the row at the bike's own `top`), its octave as the inverter tone and a whirr an octave below; throttle sets loudness and brightness. `assets/sound/listrik.wav` (two loops) is fetched when such a bike is first shown with sound on; before that and offline one oscillator and a noise band play. In `listrik.json` the field `rpm` is the main tone in Hz.
- Loudness is the `0.075` in `listrik()`, the share of the whistle the `0.16 + 0.14 * thr` on its loop. The path never reads `bike.racing`.
- The first version (whistle to 2350 Hz, as loud as the whirr, total 0.088) measured 4 to 5 dB under the old petrol voice and the user still found it "too piercing, and too loud": at top speed it was a pure tone, 14 dB above wind and tyres, with nearly all its energy above 2 kHz. Now the motor is level with wind and tyres at top speed (-45.7 against -37.2 dBA on `ola`) and the tone is 10.7 dB lower. A pure tone between 2 and 4 kHz is loud to the ear at any level: judge a whine by how far its tone stands above the wind, not by dBA against the engine it replaces. `.work/tmp/listrik/lunak.py` (not in git) prints these numbers in a minute.
- Loops cut from a part that speeds up or slows down pulse even after the pitch is straightened, because the fixed resonances then sweep: cut steady stretches only. A loop in one piece needs its tail folded back onto its start, or the seam clicks.
- The low tones of a scooter motor (334 and 371 Hz) beat 37 times a second and sound like an engine: filter them down.
- Two offline renders of the same file differ by up to 1e-5: compare a new version against a repeat of the old one, not for equality.
- Freesound without a login: `https://freesound.org/search/?q=...` and the `data-mp3` previews (`-lq` changed to `-hq`); the original files need a login. The Wikimedia API turned a scripted request away.

The Omo X (`tools/omo.py`, key `omo`)
- Rebuild: `python -P tools/omo.py`, `python -P tools/cat_motor.py omo`, `python -P tools/lengan.py pcx omo --up 0.01 --back 0.08 --hand 0.02 0.042 -0.04 --foot 0.01 -0.005 -0.03 --toe 12`, then delete `jk_coklat_omo.bin`, `jk_kulit_omo.bin` and `r_omo.glb`. Grips and levers come from `ola`. No row in `DUDUK` of `modif.js` (electric: no Knalpot row). Its floor board touches down 1.5 % past `maxLean` 0.72: do not raise it.
- Fit the cameras of all photographs together first, then type points as pixels of the side photograph plus x: the first preview matched. The game's camera has no off-centre image point, so a camera fitted with one must be fitted again without it for the comparison picture (16 px off on a rear three-quarter view).
- Body panels that overlap as separate parts leave dark seam lines: build hood, body and box walls as one folded skin (fewer triangles too).
- A wide light bar needs `HEAD` with an x value (two spots); one spot in the middle hid the front plate.
- `cat_motor.py` takes the bike before the flag (`cat_motor.py ola --bagian`); the other order prints nothing.

The Forza 250 (`tools/forza.py`, key `forza`)
- Rebuild: `python -P tools/forza.py` (`--potong`, `--miring`, `--daftar`), `python -P tools/cat_motor.py forza`, `python -P tools/lengan.py pcx forza --up 0.034 --hand 0.034 -0.004 0.052 --foot 0 0.020 -0.02 --toe 8`, then delete the three extra files. Mechanical parts come from `pcx`. Its paint rule selects by a region of the picture (`uv(...)`), so a change of colour in the script does not touch it. `helm` in `bonceng.js` is the value of `pcx`, not measured.
- The whole job took an hour: 20 minutes for photographs, camera fit and measuring, a few minutes to write the builder, the rest waiting for browser runs. Fit the cameras of three or four photographs together, solve the corners of the panels from them, then write the whole body in one go.
- The camera fit needs a sparse Jacobian (a dense solver ran four minutes without an end), and two known lengths across the bike (axle bolts, bar width), or widths come out 8 to 10 % too large.
- Smoothing normals across faces that meet at less than 34 degrees (the wrapper round `lipat` in `forza.py`) takes most of the faceted look away without a triangle.
- A rider on a bike with a donor's grips: `--hand` is how far the grips were moved, minus `--up`.
- The numpy preview is brighter than the game: do not correct a colour by it. Bare pipe ends catch the sun as white spots: cover them with a dark sleeve and list it in `potong`.
- Wikimedia Commons answered every scripted search with 429 that day; a press set of the maker (15 pictures, for the 300 with the same body) was enough.

The XMAX 250 (`tools/xmax.py`, key `xmax`)
- Rebuild: `python -P tools/xmax.py`, `python -P tools/cat_motor.py xmax`, `python -P tools/lengan.py skywave xmax --up 0.085 --back 0.03 --hand -0.04 0.027 -0.103 --foot -0.014 -0.048 0.03 --toe 11`, then delete the three extra files. Nothing comes from the NMax; grips, switches, cups and levers are those of `tools/srgt_donor.npz`. 36,910 triangles. The belly edge touches at 0.735 rad: `maxLean` is 0.72.
- Look first for a turntable set on the maker's site (36 pictures round the bike): one fitted camera, every corner solved from two or three views, and the first build matched from all sides. Fix the image centre in the fit and cap the evaluations (80): 6 s instead of a timeout.
- `xmax.py` wraps `lipat()` with `lembut=<degrees>`: folds below that angle are shaded as one curve, sharper ones stay creases (38 for most panels, 62 for a soft leg shield, 17 for a nose with a crest).
- A script that imports `srgt.py` and sets its constants (`AD`, `AB`, `CAT`, `PELEK`, `SKALA`, `ZP`, `YP`) needs a `simpan()` of its own: `G.simpan()` writes `p_srgt`.
- `helm` for `bonceng.js` without a browser: the smallest z among the top 24 cm of `rl_<key>.glb`.

The R 1250 GS (`tools/gs.py`, key `gs`)
- Rebuild: `python -P tools/gs.py` (`--potong`, `--miring`, `--daftar`), `python -P tools/cat_motor.py gs`, `python -P tools/lengan.py bros gs --up 0.027 --back 0.03 --hand 0.047 0.062 0.013 --foot 0.040 0.058 -0.187`, then delete the three extra files. 45,326 triangles, of which the donor grips and levers of the X-ADV take about 7,000; no difference in the time per picture was measured against `zx6r`. The pegs touch first, at 0.833 rad; the cylinders are clear.
- `ukur()` in `modif.js` ignored everything above 1.12 m when it measured the tank: a taller tank needs `tinggi` in its `KOREKSI` row (`gs`: 1.15), or the tank bag sinks in.
- `dive` in `BIKES` moves the rider over the tank; it is not the dive of the fork.
- Large smooth panels (a tank) are a grid through rows of points (`bidang()` in `gs.py`); `lipat()` makes them look low-poly. Accent stripes on folded panels are faces of their own: patches laid on top cut through.
- The shared cloudy wear tile ("umum") makes light satin metal look like raw zinc: keep light plates and tubes out of it.
- Leave parts that can be turned or adjusted (bars, screen) out of the camera fit. For a photograph whose centre is off, set `elements[8]` and `[9]` of the game camera's projection for the comparison picture.
- `cek_pilih.js`: `KeyC` opens the tabs and the arrows then change tabs; to change the bike use `tekan=ArrowRight,Enter` or `pad15,pad0`.
- Running another bike's builder "for comparison" rewrites that bike's model (`srgt.py` wrote `p_srgt.glb`): `git checkout` the file afterwards.

The Ninja R and Ninja RR (`tools/ninja.py`, keys `ninjar` and `ninjarr`)
- One script builds both: frame, engine, expansion chamber, wheels and tank are shared, cowl or fairing, lamps, tail and livery are each bike's own. Rebuild: `python -P tools/ninja.py` (`--potong`, `--miring`, `--daftar`), `python -P tools/cat_motor.py ninjar`, `python -P tools/cat_motor.py ninjarr`, `python -P tools/lengan.py r3 ninjarr --up -0.005 --back 0.05 --hand 0.02 0.002 -0.047 --foot 0.015 -0.033 0.074`, `python -P tools/lengan.py r15 ninjar --up 0.085 --back 0.07 --hand 0.027 -0.004 -0.109 --foot 0.02 -0.093 0.061`, then delete the three extra files of both keys. First to touch: the foot peg of the R at 0.887 rad, the belly of the RR at 0.858.
- Two-stroke rows: `tak: 2`, `pitch` 1.95, `rekam.pitch` 1.5, `cincin` 1.1 (the RX-King has 1.75, 1.35 and 1). Set without listening.
- Only three small right-side pictures of the R were found: its front, rear and dials are inferred from the RR. A small web picture can be squeezed in width (the R's by 5.5 %): check that the tyres are round before measuring.
- A front projection of a livery tears the stripes on the sides of a small cowl: use the side projection there. Tank and fairing share one side picture, so end each drawing at the panel's own edge or a band lands on the neighbour.
- Silver parts with a metalness of 0.5 or less get the blotchy dirt patch and look galvanised: use 0.55.
- `condong` in a row of `bonceng.js` puts the passenger's hands on the thighs when the rail is out of reach: leave it out on an upright bike with a grab rail.
- `rak` on a bike with `dive`: the top box moves another 0.19 m back, so start about 0.2 m ahead of the tail lamp.
- In first person look for daylight between the dial and the cowl (the R needed a dark floor there).

The job as a whole
- Six bikes by five agents took 38 to 73 minutes each. In every report the photographs, the camera fit and the builder together were 20 to 40 minutes and the rest was waiting for browser runs, with six agents sharing three browser places. The next job of this size: three bike agents at a time, or one queue for all pictures.
- The count of running browsers must come from a `.ps1` file: the one-line PowerShell command of the brief broke on the quoting in Git Bash, and one agent started without counting.
- Wikimedia Commons refused every scripted request that day (429, then 403). What worked instead: the maker's press set, a turntable set of 36 pictures, sales pages.
- `cek_modif.js` keeps luggage and passenger from one page to the next within a browser session: pass `boks=tanpa&samping=tanpa&bonceng=tanpa`, or take the plain pictures first. Three agents lost a set of pictures to this.
- Merging: `tools/gabung_daerah.py <name> .work/cek/<job>/base` placed all inserted lines; by hand went the list lines of `JENIS`, `cocok()`, `var BIKES` and every `DUDUK` exhaust row after the first (its anchor `};` is not unique). Afterwards check that every line of the agent's file that is not in the base is in the merged file: a few lines of Python find a dropped row at once.
- The base folder of the merge must hold every shared file, also `bahasa.js`.

The portrait screen of a phone (`#putar`)
- It lies over everything, also over the first loading screen, and `main.js` builds its menus (`build()`) late in loading, just before steps that hold the page for seconds. So `muat.js` now sets the body classes `touch` and `nofs` at once, owns the click of that one button (`main.js` skips it when it sets `.fs` buttons), and writes the loading line and bar a second time into `#putar` (`pMsg`, `pBar`, shown while the body has `memuat`). A press sets `.sibuk` (a ring that turns by a CSS animation); a refused full screen or turn sets `.tolak`, which asks to turn the phone.
- A tap that arrives while a building step holds the page is answered only when the step ends: nothing but compositor animations (the bar, the ring once it is there) moves meanwhile.
- A phone in a test: a Playwright context with `has_touch`, `is_mobile` and an Android user agent at 390 x 780 (`.work/tmp/putar/uji.py`, not in git). Headless Brave grants full screen and refuses `screen.orientation.lock`; replace `ScreenOrientation.prototype.lock` in an init script to see the state in between.

### Found while adding the CB150X (2026-12-31)

- Rebuild: `python -P tools/cb150x.py` (`--daftar`, `--potong`, `--miring`), `python -P tools/cat_motor.py cb150x`, `python -P tools/lengan.py bros cb150x --up -0.025 --back 0.05 --hand -0.016 0.025 0.003 --foot 0.022 0.090 -0.200`, then delete `jk_coklat_cb150x.bin`, `jk_kulit_cb150x.bin` and `r_cb150x.glb`. 41,944 triangles; grips, switches, cups and levers are those of `tools/srgt_donor.npz`, the engine is the block of `xsr.py`, narrowed. First to touch: the shield at the front of the silencer, right side, at 0.826 rad (`maxLean` 0.81). Time per picture as `gs` and `bros` (12.1 ms against 12.3 and 12.1 in one probe).
- One agent, alone on the machine, took 50 minutes from the brief to the report; the merge was `git apply` of its diff, because nothing else had touched the same files.
- Importing `xmax.py` sets the globals of `srgt.py` (`AD`, `AB`, `CAT`, `PELEK`, `SKALA`, `ZP`, `YP`) to the XMAX's: set your own after the import.
- `aus()` in `gs.py` remaps the picture coordinates of every part it takes for plain. A part with a drawing of its own (a headlamp face) needs a material of its own, with its coordinates set after `aus()`.
- Two silencer parts lying inside each other: `potong` takes one and the racing pipe shows the other as a dark disc behind it. Build the silencer as one closed part.
- A side-projected livery smears on panels that face forward: leave those plain. Open grooves in a shroud show the gold fork through them: put a black sheet behind.
- A front plate under a beak hangs in the air: the builder adds a small carrier.
- `cek_roda.js` gives low shares for thin black spokes too (0.17 front, 0.08 rear) although the wheels turn: judge by the picture.
- In a sheet of several bikes with `pandang=mata` the first cell is taken before the look has settled (it looks higher): list the bike twice and judge the last cell.
- A ride at speed without waiting: `await g.setBike('<key>')`, `g.G.manual = true`, `g.G.auto = () => ({ x: 0, g: 1, b: 0 })`, 3,000 calls of `g.step(1 / 60)` at `suramadu`, counting `P.air` and `P.down`. Start the page with `--place suramadu` (or wait 6 s after a teleport: before that the bike is still in the old region and falls), and take the traffic away first (`g.opt.cars = 0; g.traffic.fill(0, P.s)`), or the bike falls on a car and it looks like a fault of the bike. At `kelok` the auto steer holds the bike to 69 km/h; on the bridge it reached 117 of its 131. The speed dial is not updated in manual mode.

### Found while adding the Winning 100, the Grandia, the Aero-K 155, the made-up names and the two-stroke smoke (2026-12-31)

Names
- Since 2026-12-31 every bike has a made-up name (`CLAUDE.md`). The sections above were written before and call the bikes by their earlier names; go by the key. Keys and file names were not changed. A name stands in `BIKES`, in `var BIKES` of `server/stats_page.js` and in the first column of `jalan-desa/CREDITS.md` (also inside the rows of bikes that took parts from it). Names are not translated; a note is, so a changed note needs its entry in `bahasa.js` changed with it.
- The longest names (`Klasik Inggris 500`, `Petualang GT 200`) fit the selection screen at 390 x 780 and 740 x 360.

The three bikes
- `win` (all in code, no donor): `python -P tools/win.py` (`--daftar`, `--potong`, `--miring`), `python -P tools/cat_motor.py win`, `python -P tools/lengan.py cb125 win --up 0.012 --back 0.02 --hand 0.020 -0.018 -0.062 --foot 0 0 -0.023`, then delete `jk_coklat_win.bin`, `jk_kulit_win.bin` and `r_win.glb`. 42,859 triangles. The rider's pegs touch at 0.865 rad (`maxLean` 0.83).
- `grand` (grips with switches from `mxking`, komp 27 and 28): `python -P tools/grand.py` (`--potong`, `--miring`, `--daftar`), `python -P tools/cat_motor.py grand`, `python -P tools/lengan.py revo grand --up -0.005 --back -0.07 --hand -0.005 0.020 -0.106 --foot -0.012 0.040 0.03`, then delete the three extra files. 33,420 triangles. The rider's pegs touch at 0.711 rad (`maxLean` 0.70).
- `aerok` (grips, switches, cups and levers of `tools/srgt_donor.npz`): `python -P tools/aerok.py` (`--miring`, `--potong`), `python -P tools/cat_motor.py aerok`, `python -P tools/lengan.py pcx aerok --up 0.036 --hand 0.002 -0.016 0.060 --foot -0.03 -0.006 -0.045 --toe 9`; from `pcx` no extra files are made. 42,360 triangles. The radiator cover touches at 0.75 rad (`maxLean` 0.74).
- Three agents at a time took 54, 60 and 67 minutes. No difference in `frame ms` against `ybr`, `cub` and `nmax`.
- Parts without a picture of their own read the pixel (.97, .97) of the bike's picture: keep that corner white, or every chrome and alloy part takes the colour painted there.
- `pipa()` gives NaN corners when its first two points are the same; the part vanishes with only a numpy warning.
- Photographs of a bike on its stand show the bars at full lock: give the front group a steering angle of its own per photograph in the camera fit. Check a photograph for mirroring by its lettering.
- A soft bag on a bike with a high grab rail lands on the rail: give the `BIKES` row a `jok`.
- At `kilometernol` the paving lies above the wheels' ground and tyres look flat; judge tyres at `kelok`.
- `tools/cat/<key>.json` needs the key `pilih`.
- A drawing laid flat on a panel tears where it crosses a sharp fold: end it before the fold and begin anew after it. A part laid on a curved surface needs 5 to 8 mm of lift.
- `potong` needs a point for every separate piece of the stock silencer (bolts, heat shield, brackets); one part name for all of them lets `--potong` list them.
- `cek_modif.js`: `pandang=mata` must be the only or the first view (the field of view eases with `dt`, and the probe draws with a `dt` near 0). Defaults such as `boks=tanpa` must come after the wanted choice in the address: the first value counts. Chrome differs between two runs of one view, because the sky reflection is not always ready.
- `cek_pilih.js`: start from the neighbour in the kind's list (`motor=ybr&tekan=ArrowRight`) and end `tekan` on the bike, without `Enter` or `pad0`. It stores the colour and the language it chooses for the rest of the browser session: run it last.
- `sed -i` in Git Bash writes LF line endings. Git does not show it, but `tools/gabung_daerah.py` and every script that splits on CRLF then sees the file as one line. Two agents and the main session did this in one job: edit with the Edit tool or with Python and `newline=''`, and check with `git ls-files --eol`.
- Merging three bike agents: `gabung_daerah.py <key> .work/cek/<job>/base`, then by hand the `BIKES` row when the main session changed the row it stood before, the key in `JENIS`, the name in `var BIKES`, and the row of `CREDITS.md` when its neighbour was renamed. Then check that every line of the agent's files that is not in the base is in the merged file.
- Another session can commit in the same folder while a job runs, and takes along whatever is changed in the files it adds (here the renamed list of `server/stats_page.js`). Look at `git log` before the commit.

The two-stroke smoke (`kepul()` in `main.js`)
- A bike with `tak: 2` gives puffs from `ujungKnalpot(k, racing)` of `modif.js` (the end of the slip-on's place in `DUDUK[k].kan`; for the stock silencer at the height where the slip-on begins) while `P.rpm` is below about 4,600, more with throttle. Idling fills `asapIsi` in 2.5 s; it comes out as a thicker cloud when the throttle opens. Only the player's bike; opponents and online riders have none.
- The cards are a `Debu` of `sebar.js` of its own, hung in the scene with `{ root: scene, st: {}, dekat: true }`: only six regions have a `site.debu`. `dekat` selects a second material that fades the cards from 1.3 m towards the camera in place of 4 m; with the shared one smoke 2 to 3 m from the camera is invisible.
- One draw call while puffs live (200 against 199), no difference in `frame ms`. To compare in one probe: `g.BIKES.rxk.tak = 0` switches the smoke off.
- The riding camera cuts the picture at about the number plate, and what drifts back from the tail leaves the picture faster than it rises. So the puffs rise 0.3 to 0.5 m/s and drift back slowly at a standstill; even so the smoke is only a light haze beside the tail there, and on the classic scooters (outlet at 0.22 m) it stays below the picture. It is plain from the side and in a photograph.
- A strength of 0.12 was invisible against grass by day; the puffs have 0.3 to 0.46.
- `tools/shot.py` takes its picture one to two seconds after the probe returns (it measures the frame time first). To show one moment, end the probe with `g.G.manual = true; g.draw(0.0001)`: the loop stops and the canvas keeps that frame. `kepul()` runs in `loop()`, not in `step()`, so a ride in manual mode shows no smoke.
- A probe camera for the running game: replace `g.renderer.render` and set the camera there when it is called with `g.camera` (as `cek_modif.js` does); the loop keeps running.

### Found while taking makers' names out of the model pictures and adding pictures to the menu buttons (2026-12-31)

- 44 of the 103 pictures in `jalan-desa/assets/models/` carried a mark: 15 bikes of the player, 4 of the traffic, all five jackets and the leg pictures (a neck label and a jeans patch), eight cars sharing the same tiles (a tyre name), the bus, and oddities (a web address on a tile, a foreign number plate's emblem, the star of a picture-making program). The 17 bikes built in code were clean. The five `jkt_*.glb` hold their pictures inside the file; nothing readable was found in them.
- `tools/hapus_merek.py` saves with the picture's own quantisation tables and colour sampling (`qtables=`, `subsampling=` from the opened file). `quality=92, subsampling=0` made every patched picture 27 to 51 % larger. For many patches on one picture work the table out first and apply it once to the untouched original (copy it to `.work/tmp/merek/asli/` before the first patch): each `tambah` saves the picture again.
- The smooth fill takes its colours from the pixels just outside the rectangle: an edge that cuts a letter, or two rectangles that meet inside a word, leave a glow. Cut only in the gaps between letters; `--rata` or `--warna` where that cannot be done. Rectangles must not overlap and should be 2 pixels or more each way, or the plain run reports them as changed or applies them again every time.
- The same car tiles sit in eight atlases (`ace`, `carter`, `conquer`, `kiri`, `shvan`, `truk_lct07`, `truk_lct95`, `urban`), in `carter.jpg` at another offset: a patch there is made eight times.
- Agents working at the same time in one folder: the plain run applies every table, also another agent's half-made one. While others work, apply only your own pictures (`pasang('<picture>')` from Python).
- A text in the patch table goes into the public repository: it says "maker's name on the tank", never the name.
- Modelled lettering (`p_r15`, `p_r3`, `p_pcx`): faces of their own colour lying a millimetre above a panel. Giving them the panel's colour is not enough, they are lit differently and stay readable; the table sinks them 4 to 12 mm under the panel as well (`geser`). On a bike coloured by its picture the letters differ from the panel only in `TEXCOORD_1` (chrome: `rmdari`). `tools/cat_motor.py --lihat <key> --pilih "<rule>" --pandang kiri,kanan --skala 1000` draws the bike with the chosen faces in pink without a browser (two or three views; with four it stops with an error). The numbers of the connected parts in the paint rules (`K(...)`) do not move: no face is taken out.
- The pictures of the menu buttons are style rules only (`index.html`, the line after `.sj{...}`): `::before` with a mask from an inline SVG in the colour of the text, keyed by the button's id. The code and `bahasa.js` set the words of several of these buttons (`tulis`), which would wipe a picture written into the button. No real company's logo: the link to the source code has a plain `</>`.
- A picture in front of the words makes a button wider than its words alone, and one wrapped label in the two-button rows of the map screen pushed the last row off a 768 px screen. Measure every button with and without the pictures at 1366 x 768, 1280 x 720, 740 x 360 and 390 x 780, in both languages (a probe that adds a style hiding the `::before` rules, measures, removes it and measures again). `#bukuBtn` shrinks with the width of the list (`cqw`, `.aksi` is a size container); below 561 px of height the map screen has no pictures.

### Found while adding buttons and a wheel to the phone controls (2026-12-31)

- Every control on the screen only writes `touch.x`, `touch.g` and `touch.b`; `input()` in `main.js` is the one reader. The choice is `opt.kiri` (`analog`, `tombol`, `setir`) and `opt.kanan` (`analog`, `tombol`), shown by the body classes `kiri-*` and `kanan-*`; the rows in the start menu have the class `gyr` (phone only). The controls page takes a list as the phone entry for texts that differ (`kontrol.js`, `.jv`).
- A real held finger in a test: `ctx.new_cdp_session(page)` and `Input.dispatchTouchEvent` (`touchStart`, `touchMove` with all points still down, `touchEnd` with none). `__g.input()` returns what the bike gets. Script: `.work/tmp/jari/uji.py [width height]` (not in git).
- Below 641 px of width AUTO STEER and GYRO stand at the left edge under the turn signals: anything new at the bottom left must stay below y = 230 there.
- The settings of the start menu are in four tabs (`#mTab`, `tabMenu()` in `main.js`, `opt.tab`): `diri`, `kemudi`, `dunia`, `grafik`. A new setting goes into the `.opt.tabp` panel of its tab in `index.html`; Mode and the buttons below stay outside. The panels lie on top of each other in one grid cell (`#mIsi`) and the closed ones are only invisible, so `buttons()` leaves out `.tabp:not(.on)`: `offsetParent` alone does not tell. LB and RB step through the tabs.
- A gamepad in a test: replace `navigator.getGamepads` by a function that returns one object with `mapping: 'standard'`, four axes and 17 buttons, and set a button pressed for 120 ms (`.work/tmp/jari/uji_pad.py`, not in git).

### Found while adding the button "Hubungkan lagi" (2026-12-31)

- A socket that closes while the page is hidden says nothing about the server: a phone closes them. `lost()` in `net.js` used to count each one as a failed attempt, and a connection of under a minute does not reset the count, so a player who left the tab a few times waited 5 minutes (`WAITS`) and saw "Server online tidak terjangkau" until a reload. Now such a loss is not counted, a return to the page (`bangun()`) tries at once, and a socket that still looks open is asked with a ping and dropped after 5 s of silence.
- `net.putus` says that the player may ask for another try, `net.ulang()` does it: `#mpUlang` in the Mode row of the start menu, and `#mpBtn` on the map, which then reads "Hubungkan lagi" and is not disabled.
- Test without the Worker: `.work/tmp/jari/uji_net.py` with the stand-in server `ws.cjs` (the `ws` package of `server/node_modules`; it stops and starts by a line on stdin) and the page opened with `?mp=ws://localhost:8790/ws`. Not in git.
- Killing `node` from Python on this machine kills a wrapper and leaves the server listening: give a test server a command to stop instead. A made-up `visibilitychange` must be dispatched with `bubbles: true`, the game listens on the window; `document.hidden` is replaced by a getter in an init script.

## 9. Keeping this guide

At the end of a job, add what you had to find out and would have wanted to read here: a fact about the code, a probe that worked, a check that caught something, a dead end. Correct statements that turned out wrong, and delete what no longer holds. One or two lines per finding, in the chapter where the next agent will look for it. Do not record what was done; git has that.
