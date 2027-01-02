# Developer notes

How six parts of Touring Fun work, what they save, and which older games they borrow from. Written for someone who opens this code for the first time.

- [1. A generated city, and country roads bent through hand-placed points](#1-a-generated-city-and-country-roads-bent-through-hand-placed-points)
- [2. Tunnels between areas, after Half-Life 2](#2-tunnels-between-areas-after-half-life-2)
- [3. Street lamps that only light near the rider](#3-street-lamps-that-only-light-near-the-rider)
- [4. A time table like the old GTA games](#4-a-time-table-like-the-old-gta-games)
- [5. Shop names, logos and shop insides from one table](#5-shop-names-logos-and-shop-insides-from-one-table)
- [6. The tools folder](#6-the-tools-folder)
- [7. Making the pictures again](#7-making-the-pictures-again)
- [8. Online mode](#8-online-mode)
- [9. The travel book](#9-the-travel-book)
- [10. Career mode](#10-career-mode)

Before you read:

- The game lives in `index.html` and `jalan-desa/src/gunung/*.js`, with some shared modules in `jalan-desa/src/*.js`. File names without a folder below are in `gunung/`.
- Coordinates are in metres. `+z` is north and `+x` is **west**, so maps are drawn mirrored.
- Names in the code are often Indonesian: *kota* city, *waktu* time, *langit* sky, *lampu* lamp, *tapak* footprint, *kolam* pool, *hujan* rain.
- Measurements were taken on 24 December 2026 on the development laptop (Windows 11, integrated AMD Radeon) in headless Brave, picture quality `sedang` (medium). Other programs were running, so read them as rough sizes, not as benchmarks.
- `window.__g` in the browser console is the debug object of the running game.

## 1. A generated city, and country roads bent through hand-placed points

![Street map and the same city in 3D](img/kota_peta.jpg)
*Left: diagram drawn from the real map data. Right: real picture from the game, seen from straight above.*

### What the player sees

Jakarta and PIK: about 79 km of side streets around the main road, with towers, shop rows, houses, parks, lamps, parked vehicles and walkers. The city is the same on every start.

### How the city is made

There are two separate steps.

**Step 1, once, on the developer's machine.** `tools/kota_buat.py` writes the map as data to `kota_data.js`.

1. It reads the main road, the interchange ramps and the landmark plots from `tools/kota_utama.json`.
2. `skeleton()` adds the avenues and larger streets that were placed by hand, with their real names. `RESERVED` and `COURTS` keep land free for landmarks and parking.
3. `subdivide()` cuts every block that is still too large with a new street, again and again, until the blocks have about the wanted size (`target()`: small in the old town, large near the towers). It tries 90 random cuts for each block and keeps the best one. Cuts through a reserved plot, sharp corners and junctions that are too close are refused.
4. Every block gets a kind: towers, shop rows, houses, park, old town and so on.
5. `loops()` finds closed tours for the city traffic.

All random choices come from one seed. The game uses 1946, the default. Running the script again gives exactly the same file, byte for byte (checked; it takes about 20 seconds).

**Step 2, at every start of the game.** Nothing about the streets is random any more.

- `kota.js` reads the data and answers questions such as "how far is this point from the nearest street?" (`streetE`, `streetsNear`, `blockAt`).
- `fillBlocks()` in `blok.js` fills the blocks. It uses a fixed seed too, `rng(2024)`, and asks `kota.js` before it puts anything down.
- `city.js` draws the buildings, `simpang.js` and `simpul.js` the flyovers and underpasses, `pik.js` the special places of PIK, `arus.js` the traffic on the tours.

| Part of the city | Made by hand | Made by the generator |
|---|---|---|
| Main road (`ROUTE` in `terrain.js`), flyovers, landmarks | yes | |
| Named avenues and larger streets, about 29 km | yes, in `skeleton()` | |
| Other streets and alleys, about 50 km | | yes |
| Kinds of blocks, traffic tours | | yes |
| Buildings, trees, lamps, parked vehicles | | yes, at load, fixed seed |

![Three seeds](img/kota_benih.png)
*Diagram: the output of the generator for three seeds. Only the first one is in the game.*

### How the country roads are made

This is where "random" is **not** the right word. The countryside is written by hand, and code adds the detail.

![Dieng as a map and in 3D](img/desa_peta.jpg)
*Left: diagram drawn from the real data of the region Dieng. Right: real picture from the game, seen from straight above.*

- The hill road of the main map goes through 74 hand-written points (`ROUTE`). Each region has its own list, `route` in `sites.js`; Dieng has 32 points for 8.7 km.
- `terrain.js` joins the points with straight legs and arcs, adds small bends of up to about 6 m on the straights (`centreline()`, and `winding()` for the regions) and smooths the result.
- The land is a formula per region (`land(e, n)` in `sites.js`): hand-placed hills and craters plus `noise()` from `jalan-desa/src/road.js`. `prepare()` then cuts the road into it on a grid of 800 by 800 points, 3 m apart.
- Towns, places, landmarks, lakes, rice, tea and forest areas are given by hand. `spur()` searches for a good spot for each side road near a point that was given by hand.
- Trees, rocks, houses and undergrowth are scattered by `world.js`, `site.js`, `sebar.js` and `rias.js` with fixed seeds, on the first visit to a region.

There is no seed to change that would give you a new country road. To make a new one, write a new `route`.

`tools/make_pulau.py` does not make roads or land: it only prepares the coastline of the world map in the menu.

![City and countryside from the air](img/miring.jpg)
*Real pictures from a free camera, with fog almost off and draw distances lifted.*

### Why it is done this way

- Drawing 50 km of streets by hand would take very long. Making them at every start would cost loading time, and a bad street could appear without anybody seeing it.
- With a data file, the map can be **checked** before it ships. `tools/kota_cek.py` tests 18 rules, for example: no dead ends, no corner sharper than 45 degrees, no street through a landmark. `tools/kota_periksa.js` then looks in the running game for things that stand in a street. On this version it found none among 11,367 buildings, 2,773 parked vehicles and 480 people.
- The file is small: 92 kB.

### Limits

- A new seed is not automatically a good city. Seed 7 passes every check of the network, seed 2026 fails one (two streets only 12.1 m apart). Always run the checker.
- The checker compares the main road, and the roads of the other regions, with a saved reference. Against `tools/kota_utama.json` the current game passes all 18 rules. An older reference (for example `.work/jakarta/utama.json`) fails the last rule with `['other regions']`, because region roads were reshaped after it was saved. After an intended road change, save a fresh reference with `tools/kota_dump.py`.
- `kota_periksa.js` lists 22 points of one traffic tour as `offStreet`, at the loop ramp of Semanggi. This has not been looked into.
- The docstring of `kota_buat.py` shows `--seed 1945` as an example. The city in the game is 1946.

### Inspiration

Cutting land into blocks with streets and then filling the blocks is a common way to generate cities, and many open-world games fill their blocks from sets of building parts. This generator does not follow one particular game.

## 2. Tunnels between areas, after Half-Life 2

![Diagram of a crossing](img/terowongan.png)
*Diagram: the road, the screen and the memory during a crossing.*

### The idea in Half-Life 2

In the Source engine every level is a separate map. The level change is a `trigger_changelevel`, together with an `info_landmark` that exists in both maps. The player leaves one map near the landmark and appears at the same spot next to it in the other one. The two pieces look the same, so after a short "LOADING" it feels like one place. Designers often put this in a corridor or a tunnel, where little can be seen. Each map holds only what the player can see from inside it: fly out with `noclip` and there is nothing behind the walls.

### How it works here

The areas are the main map, twenty-four regions (on Sumatra: Sabang, Banda Aceh, Medan, Danau Toba, Sumatera Barat, Danau Maninjau, Lampung; on Java, Bali and Lombok: Tangerang and Citorek, Ciletuh and Pelabuhan Ratu, Subang, Pangandaran, Dieng, Merbabu and Merapi, Jogja, Lawu and Magetan, Pacitan, Tulungagung and Trenggalek, Surabaya and Madura, Malang and Batu, Bromo, Banyuwangi, Bali, Bali Timur, Lombok) and three circuits. Two real ferries join the islands of the new part: Merak to Bakauheni and Ulee Lheue to Balohan; every other link on Sumatra is a tunnel. They all have a place in one coordinate system. The regions and circuits lie beyond `FAR` (x > 4000), in cells of 3 by 3 km, and `siteAt()` tells which cell a point is in. No road joins them.

- `SPURS` in `terrain.js` holds the side roads. Each runs 96 m (`TUN`) from the main road to a tunnel of 34 m (`TLEN`). `spurAt()` finds the side road at a point, and `spurTo()` finds the matching one in the other area. Two areas can have two links: the main map and Tangerang are joined at Cisiih and, since the airport road, by a tunnel at the mangrove of PIK that comes out past Soekarno-Hatta. The second pair of side roads carries `via: 'bandara'`, and `spurTo(id, to, via)` keeps the two apart. The Jakarta end is laid by hand as streets of `pantai.js`, because the search of `spur()` does not enter the city.
- `action()` in `main.js` is the trigger. Once the rider is more than 3 m inside the tunnel and heading in, it calls `cross()`.
- `cross()` fades a tunnel overlay in over the picture (`#lorong` in `index.html`, 0.25 s; the bike still rolls, about 3 m), builds the other area, puts the rider 9 m inside the matching tunnel facing **out**, at the same speed (held between 5 and 17 m/s), and fades the overlay out again.
- While the other area is built the page cannot draw: the whole build is one long frame. So the last picture of the ride simply stays on screen, with the rider in the tunnel, and the overlay lays five rows of bright lamps over it that fly outward from the vanishing point, plus the word "Memuat…". The lamps are plain CSS animations of `transform` and `opacity`. The browser runs those on its compositor thread, so they keep moving although the page's own script is busy. It looks as if the bike rides on through the tunnel.
- `World.enter()` in `world.js` keeps at most **two** regions. Going back to one of them only shows it again. A third one pushes out the one that was used longest ago (`Site.dispose()`).

The tunnel is only 34 m long. Its far end is a flat wall with a picture on it: the same tunnel going on for 300 m, drawn in perspective for an eye 3 m up and 28 m away (`tunnelFar()` in `site.js`, one canvas texture shared by all tunnels). The rider never gets near it, because the crossing starts 3 m inside, so the trick is not seen from close up. The loading lamps of `#lorong` fly out of the same vanishing point.

Two variations: between some islands there is a harbour instead of a tunnel, with a short "Menyeberang ke ..." screen for the ferry; and a side road to a circuit ends in the pits, where you leave again with `E`.

![A crossing in the game](img/terowongan_foto.jpg)
*Real pictures from the game: the main map to Subang.*

### Behind the scenery

![The edge of a region](img/ujung.jpg)
*Real pictures from a free camera outside the region Dieng.*

A region is a square of 2.4 km and then stops. The player never sees the edge, for these reasons:

- The rider is stopped 12 m before the edge of the land (`step()` in `main.js`).
- The camera draws nothing beyond 2600 m, and the fog has swallowed the land before that.
- The mountains on the horizon are a painted cylinder with a radius of 1500 m that moves along with the camera (`addMountains()` in `jalan-desa/src/world.js`).

Inside an area the same idea goes on at a smaller scale:

- `Kolam` (`kolam.js`) sorts the copies of a shape into squares of land and draws only the squares that are near and in view, plus those close to the camera that may throw a shadow into the picture. At Sudirman that was 4,801 of 56,759 copies, and the whole picture took about 400 draw calls.
- Far land tiles use a coarser grid, and most objects have a distance beyond which they are hidden (`userData.far`).

### What it saves

Measured while riding in at 12 m/s:

| Crossing | Longest frozen frame | From trigger until the new area shows |
|---|---|---|
| Main map to Subang, first visit | 3.8 s | 4.2 s |
| Subang to Dieng, first visit | 5.2 s | 5.5 s |
| Dieng to Jogja, first visit | 5.7 s | 6.0 s |
| Jogja to Dieng, still in memory | 0.45 s | 0.75 s |
| Dieng to Subang, thrown away before | 2.4 s | 3.1 s |

Without this trick all of it would be added to the first loading screen, and all twenty-four regions would have to stay in memory.

The table was measured before the tunnel overlay existed, when the screen went black instead. The overlay does not change the build, so the times should hold; a recording of the main map to Subang with the overlay showed it for 6.4 s in headless Brave, with a new screen picture about every 0.1 s throughout.

### Limits

- The bike does **not** really keep riding while the other area is built. All the work happens in one long frame; the picture under the moving lamps is frozen, so the walls, the road and the speedometer stand still and steering does nothing for those seconds. Ferries and circuits still use a plain dark screen.
- The overlay's vanishing point is fixed at 37 % of the screen height, which was matched by eye to the normal ride camera. The saddle view and other window shapes were not checked.
- Nothing is prepared in advance. The build starts when the trigger fires.
- The main map is never thrown away, so "two areas in memory" really means the main map plus two regions. The pale strip on the horizon of the left picture above is its sea.
- `dispose()` frees the scenery but not the ground arrays that `prepare()` made (`HT`, `NI`, `DM`), about 7.7 MB for every region visited. This makes the second visit faster, but the memory is never given back.
- The rider comes out at a fixed spot in the left lane, not at the same offset as with an `info_landmark`.
- A rework that builds the next area in small pieces while the rider really rides through a longer tunnel was started and is paused (unfinished copy in `.work\darat`). This chapter describes the version that can be played today.

## 3. Street lamps that only light near the rider

![Lamps from above](img/lampu_diagram.png)
*Diagram, drawn from the real lamp positions and the formula of the first version: four lights, one lamp each. Today there are five, and each serves a group of lamps (see below). The principle is the same.*

### What the player sees

At night every street lamp seems to light the road, as far as you can see. There are 2,392 of them on the main map.

### How it works

Only **five** real lamp lights exist, `pju` in `main.js` (*pju* is the Indonesian short form for public street lighting). A light does not belong to one lamp but to a **group** of lamps that stand close together:

- `gugus()` sorts all lamps into groups once: a lamp joins a group whose middle is nearer than 13 m (and at about the same height), up to 6 lamps. On a country road every lamp is a group of its own. Around Gedung Sate, where lamps stand 5 to 10 m apart, a group has 2 to 5 lamps. The main map has 2,538 lamps in 2,335 groups.
- The light of a group hangs in its middle, a little higher for a wide group, and is `n ** 0.4` times as strong as one lamp (1.6 times at most).

For every picture:

1. The draw loop collects the groups with a lamp that is on, and measures how far each is from a point 22 m in front of the rider (in the direction of view), in the list `dekat`.
2. `streetLight()` sorts them and gives the five real lights to the nearest five.
3. The strength of each fades with distance: `clamp((end - d) / 14, 0, 1)`, where `end` is the distance of the **sixth** group (95 m at most). A group has therefore faded to nothing at the moment when it loses its real light to another one.

The first version had four lights, one lamp each. In a dense street all four then sat within 10 m of the rider, and a bright patch travelled along with the bike while the rest of the street stayed dark. With groups the five lights reach about 50 m there.

The other lamps are paint:

- **Glow.** `fleet.lampAt()` (`jalan-desa/src/fleet.js`) puts a glowing sprite on the head of every lamp near the rider. The lamps of vehicles use the same pool of 400 sprites.
- **Disc.** `Tapak` (`tapak.js`) lays a soft warm disc on the road below each lamp up to 300 m away, 512 at most, all in **one** draw call. In the pictures below there are 106.
- A disc fades out as the real light of its group fades in. In a group of several lamps the discs keep a part of their strength, because one light stands in for all of them.
- **From the hills** the lamps are replaced by `CityLights` (`lampu.js`): the whole city is one cloud of 17,011 points. It fades in between 380 and 900 m of distance, and between 40 and 105 m of camera height, so no points float around when you ride in the streets.

`pijar()` in `waktu.js` gives every lamp its own moment, so at dusk they come on one after another.

![Lamps in the game](img/lampu_foto.jpg)
*Real pictures from the game: everything on, then without discs, then without real lights, and the city from the hills.*

### Why only five

The usual reason is that each real light costs time on every pixel it reaches. That is true here, but a second reason turned out to be much stronger. In three.js the **number** of lights is written into the shaders, so when it changes, every material must be compiled again. For a test, more real lights were placed at the next lamps of Sudirman:

| Real lamp lights | Time per picture | First picture after the change |
|---|---|---|
| 4 (the game then) | about 20 ms | |
| 12 | about 20 ms | 11 s frozen |
| 20 | about 21 ms | 16 s frozen |
| 36 | about 27 ms | 30 s frozen |

This leads to two rules in the code:

- The five lights are **always** in the scene, by day too, with a strength of 0. Dusk then needs no new shaders. `warmLamps()` also draws the discs, the city lights and the rain once behind the loading screen.
- `awan.js` changes the light code of three.js so that a light that does not reach a pixel is skipped there. That keeps the five cheap by day.

**Never add or remove a light, or switch `visible` on one, while the game runs.** Set its `intensity` to 0 instead.

### Limits

- Discs light only the road. A wall, a tree or a vehicle beside a distant lamp stays dark until the lamp gets a real light.
- A disc is flat, so it does not follow kerbs or steps. `foot()` tilts it with the slope outside the city.
- The real lamp lights throw no shadows.
- When more than 400 glow sprites are needed, the last ones are left out.
- A group is lit from its middle, so the ground right under each of its lamps gets less real light than from a lamp of its own. The discs make up for a part of that.
- The fifth light was compared with four in the countryside by day and at night: the frame times of the two overlapped (17 to 37 ms on both, a busy laptop), so no cost could be measured.

### Inspiration

Older open-world games had the same problem with much less power. A common answer was to draw lamp light as a glow sprite and a bright patch on the ground, with only a few real lights near the player.

## 4. A time table like the old GTA games

![The table as a chart](img/waktu_tabel.png)
*Diagram, drawn from the values that the running game uses.*

### The idea in GTA

GTA III, Vice City and San Andreas have a clock on which one game minute lasts one real second, so a day takes 24 real minutes. The file `timecyc.dat` holds a table for every kind of weather with one row for each key hour: colours of the sky, strength of the light, fog and so on. For every picture the game blends the two rows around the present hour, and it blends the old weather into the new one.

### How it works here

`waktu.js` does the same.

- **Three tables.** `CERAH` (clear) has 20 key hours. `MENDUNG` (cloudy) has 13. `DERAS` (rain) is computed from the cloudy one: darker, with thicker air.
- **One row** holds the mix of sky pictures, strength and colour of the sun or moon, fog density and colour, exposure, and factors for vehicle lamps, darkness, street lamps, lit windows, far mountains, cloud shadows light through leaves, and the name of a row of `GRADE` (the picture finishing, see below).
- **The key hours are not evenly spaced.** They crowd around 5 to 8 in the morning and 16 to 20 in the evening, where the light changes fast. From 9:00 to 15:18 three rows are enough.
- **For every picture**, `sasaran()` blends the two rows around the hour in a straight line (`dariTabel()`), then blends clear, cloudy and rain by two numbers from 0 to 1, `awan` and `hujan`. `terap()` hands the result to the lights, the fog and the shaders. No value is switched, so nothing jumps.

Some numbers:

| What | Value |
|---|---|
| Whole day (`SEHARI`) | 24 real minutes |
| Night, about 20:00 to 4:00 (`MALAM`) | runs 1.6 times faster: about 6 of the 24 minutes |
| One game minute | about 1.1 s by day, 0.7 s at night |
| Sun | rises in the east at 5:45, 59 degrees high at noon, sets in the west at 18:00 |
| Change from moon to sun and back | 5:39 and 18:21, at moments when the light has a strength of 0 |
| Street lamps, clear evening | the first after 17:30, all on by 18:25 |
| Street lamps, clear morning | begin to go out after 5:06, all off by 6:17 |

There is only one directional light. At night it plays the moon.

**Rain** follows the numbers in `HUJAN`, all in game hours. The chance of clouds is highest in the early afternoon (0.22 per game hour at 13:00). Clouds gather for 0.7 hours, and 30 % of them bring no rain. A shower lasts 0.4 to 1.4 hours. The road is wet after 0.35 hours of heavy rain and needs 2.2 hours to dry (`basah`). On 45 % of the mornings there is mist in the hills.

**The sky** is in `langit.js`. It has seven layers made from only four pictures: three photographs and one painted night. A sunrise, for example, is the sunset photograph mirrored. The sun itself is not in the pictures: the shader draws its disc where the clock puts it, small and white high up, larger and orange near the horizon. The shader adds the layers up with the weights from the table, so any sky can fade into any other without loading anything. The light that the sky throws on the world is mixed in the same way from seven prepared maps, and only when the result would differ by more than half a percent.

The weight of a layer can be three numbers, its strength in red, green and blue. At golden hour the sunset photograph is added in orange and the clear sky in blue, so the side of the sun glows and the far side stays cooler. The blue hour (about 18:35) is mostly the clear daytime sky in deep blue.

**A low sun is a strong sun.** Light that comes in at 7 degrees gives a flat road only an eighth of its strength, so the table lifts the sun to 5.2 at 17:30 (noon: 2.7) and lowers the exposure at the same time. Walls and trees that face the sun light up, and the road still shows long shadows.

**The picture finishing** (`pasca.js`, not at the lowest graphics level) takes 15 numbers from the same blend: where bloom begins and how strong it is, tint, saturation, contrast, vignette, and a split tone. `gelap` is what the dark parts of the picture are multiplied with, `terang` the light parts, `batas` the brightness between them. Rows: one per weather of the menu, `emas` for golden hour and `biru` for the blue hour. Things that shine by themselves are left out.

**The eye in a tunnel** (`mata()` in `pasca.js`): by day the picture gets up to 45 % brighter inside a tunnel, and the glare fades within about two seconds after leaving. It depends on the place of the rider, not on the picture, so it cannot pump. `SILAU[0] = 0` switches it off.

![A day and four kinds of weather](img/waktu_foto.jpg)
*Real pictures from the game: twelve hours of one day, and 16:00 in four kinds of weather.*

### What it saves

- One small table drives everything. To make the evening redder, change one row.
- Sky and light need no loading during the ride, and no new shaders.
- The running clock costs next to nothing: in an earlier comparison of five places, the number of draw calls stayed within 4 of the version with fixed skies.

### Trying it out

In the browser console:

```js
__g.waktu.set(17.5);        // 17:30
__g.waktu.speed = 60;       // 60 times faster; 0.0001 = almost standing still
__g.waktu.rain(1, true);    // full rain right now
__g.waktu.rain(0, true);    // dry again right now
```

### Limits

- The path of the sun is the same every day, as in December. There are no seasons and no phases of the moon.
- Offline the clock stands still during a race, so that all laps have the same light and grip. Online it runs on, because it must be the same for everybody.
- A fixed sky chosen in the menu is one single row (`tetap()`). It does not use the tables. Its numbers are in `WEATHER`; `lapis` there gives the strength of the sky per colour.
- Offline, clouds, rain and mist use `Math.random()`. For pictures or tests, set them yourself as shown above. Online they come from the shared time (chapter 8).
- Between two rows the blend is a straight line. If a change looks too sudden, add a row.

## 5. Shop names, logos and shop insides from one table

![One kind of shop, three shops](img/toko_nama.png)
*Left: the table entry of one kind. Right: real pictures, cut from the sheet the game draws.*

### What the player sees

Rows of shop houses (*ruko*) line the streets of Jakarta and of the towns. Every shop on a ground floor has a name board with a logo, and things inside that fit: motorcycles in a workshop, washing machines in a laundry, pots on the counter of a soto stall. The same kind of shop comes back under other names and colours: Bengkel Motor Sukses, Bengkel Motor Lucky, Bengkel Motor Wijaya.

### How it works

`ruko.js` holds the table `S` with 48 kinds: 43 kinds of shop and 5 closed shutters. One kind is one line:

- the first part of the name (`BENGKEL MOTOR`) and a **pool** of 3 to 5 second parts (`JAYA|WIJAYA|SUKSES|LUCKY|MANDIRI`); 172 second parts in all
- one or more small lines and one or more logos, used in turn
- the colours of the board, and the kind of front: glass, open stall, workshop, door and window, or shutter
- a list of the things inside, each with a place, a size and a colour.

`shopSheet()` draws every kind **three** times, so there are 144 shop fronts (129 shops with a name, 15 shutters). For one shop it:

1. takes the next name of the pool. The pools are shuffled once with a fixed seed (`rng(481)`), so every start of the game gives the same names.
2. keeps the colours of the kind for the first shop and takes one of 14 pairs by chance for the second and third. The second is also mirrored.
3. draws wall and front, then the things inside, then the board with logo, name and small line.

The logos and the things inside are the same sort of drawing: `GB` holds 68 of them (40 logos, 28 used only inside), each a short text of SVG path parts in a box of 40 x 40. `pic()` draws one with `Path2D` at any place and size and in any two colours. That is why the motorcycle on a board and the two motorcycles in the workshop need no picture file.

Everything lands on one canvas of 3072 x 2304 pixels (256 x 192 for a shop of 5 m x 4.4 m). A second canvas of the same size holds the light at night: the board at 70 %, and the inside as a copy of the picture with a warm or a cool tint. Drawing both took 40 to 110 ms in headless Brave, once, while the game loads.

**Where a shop goes.** The city does not store shops. A ground floor is one box in a pool (`city.js`), and the shader function `shopAt()` works out for every shop front which part of the sheet to show:

    k = (n * step + a) mod 144        n: number of the shop along the wall, a: number of the building
    step = 5 + 2 * (a mod 7)          5, 7, 9 ... 17

A shop lies at `variant * 48 + kind` on the sheet. Because 144 is a multiple of 48, the **kind** of every shop front stays the same when the number of variants changes; only the names do. The steps are odd, so the same kind comes back after 16 shops in one building at the earliest.

Name boards on posts and walls (`Details.board()` in `ruko.js`, placed by `blok.js`) show the top strip of a part of the same sheet.

![The shops in the street](img/toko_foto.jpg)
*Real pictures from the game.*

### What it saves

- **No picture files.** 144 shop fronts and their night light are 26 kB of source text in `ruko.js`, the rest of that file included.
- A new kind of shop is one line in the table, a new name one word in a pool.
- Before this there were 48 fixed shops, each with one name. Three names for a kind cost no extra work per kind.

### Limits

- The names are the same on every start. Only three names of a pool are in the world at once; which three depends on the seed.
- A shop front is a flat picture. Nothing stands behind the glass.
- The shader picks the shop, so the rest of the game does not know which shop is where. Nothing can be parked in front of a workshop on purpose.
- Two buildings side by side can show the same shop.
- A board on a post can get the part of a shutter and is then empty.
- The two canvases are three times as large as those of the 48 shops before: about 28 MB each on the graphics card, more with the smaller copies the card keeps for distance.
- The names are made from common words and first names. One of them can still be the name of a real shop somewhere.

### Inspiration

City games have long filled their streets with invented shop names, and many games make names by joining a first part and a second part from lists. This is that idea, with a logo and a shop inside added to each name.

## 6. The tools folder

Nothing in `tools/` is needed to play. All commands run from the main folder of the project. The Python tools that open a browser use the installed Brave and need `pip install playwright`.

| File | What it is for | Example |
|---|---|---|
| `devserve.py` | Web server for development, without caching. Takes missing files from a second folder, so a working copy can hold only the code. | `python tools/devserve.py --port 8101 --root .work/grafik --fallback .` |
| `shot.py` | Opens the game in headless Brave, goes to a place, runs JavaScript, prints the frame time and errors, saves a picture. Needs a running server. | `python tools/shot.py --port 8101 --place pasir --weather cerah --out bromo.png` |
| `banyak.py` | Many screenshots in one browser session, joined into one contact sheet. Places by id, points on a region's road, or top views. Needs a running server. | `python tools/banyak.py --port 8101 --sheet lembar a=@bekol b=bali:-620,520 c=top:bali:0,0,2700` |
| `cek_jalan.js` | Probe for `shot.py`: for every area a hash of its road samples, the length, the steepest grade, the lowest point and its links. Save it before a change to the roads and compare after. | `python tools/shot.py --port 8101 --js @tools/cek_jalan.js` |
| `cek_parkir.js` | Probe for `shot.py`: every parked vehicle of every area against the surface drawn below it. Lists those that are sunk in or float. | `python tools/shot.py --port 8101 --load 120 --js @tools/cek_parkir.js` |
| `offline/jalan.mjs` | The same table without a browser, in a few seconds: `terrain.js` runs in node with a stand-in for three.js (`offline/hook.mjs`, `offline/three.mjs`). With a region id it also prints the details of that region and writes data for `offline/peta.py`. | `node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs bali` |
| `offline/peta.py` | Draws the map of one region from that data: relief, fields, road, places, landmarks, links. Needs `numpy` and `Pillow`. | `python tools/offline/peta.py bali` |
| `gabung.py` | Three-way merge that goes word by word inside the long lines of this code, for work that two people did on the same file. | `python tools/gabung.py site.js base.js theirs.js` |
| `kota_buat.py` | Generates the street map (chapter 1). Needs `shapely`; `--png` also draws a map. **Write to a working copy first.** | `python tools/kota_buat.py --out .work/jakarta/kota_data.js --png map.png` |
| `kota_cek.py` | Checks a generated map and prints PASS or FAIL for each rule. Without `--utama` the last rule always fails. | `python tools/kota_cek.py --data jalan-desa/src/gunung/kota_data.js --utama tools/kota_utama.json` |
| `kota_dump.py` | Reads the main road from a running copy of the game and saves it. | `python tools/kota_dump.py --port 8102 --out .work/jakarta/utama.json` |
| `kota_utama.json` | Data, not a script: the saved main road, places, ramps and plots. Input of `kota_buat.py` and reference of `kota_cek.py`. | |
| `kota_periksa.js` | Runs inside the game and counts things that stand in a street. | `python tools/shot.py --port 8102 --js @tools/kota_periksa.js` |
| `make_pulau.py` | Makes the coastline of the world map (`pulau.js`) from OpenStreetMap: Sumatra, Java, Bali and Lombok as land with dots, the Malay Peninsula, Kalimantan and Sumbawa as far land. Downloads the data in twelve tiles into the `--raw` folder if they are missing (Overpass refuses the whole box in one query). 60 pixels per degree, as `dunia.js`. | `python -I tools/make_pulau.py --raw downloads/peta/sumatra --out .work/peta/pulau.js` |
| `cek_dunia.js` | Probe for `shot.py`: draws the world map for every area as "here" in both languages and lists labels, dots, badges, ships, leader lines and "Kamu di sini" that touch each other. Leaves the map on screen for the picture. | `python tools/shot.py --port 8101 --path "/?lihat=lawu" --js @tools/cek_dunia.js --load 90 --out dunia.png` |
| `cek_keliling.js` | Probe for `shot.py`: one sheet with views of a landmark from all round, from above and at the far detail level. | `python tools/shot.py --port 8101 --path "/?daerah=sabang&tempat=kilometernol&benda=tugunolsg" --w 1920 --h 1080 --js @tools/cek_keliling.js --load 90` |
| `cek_buku.js` | Probe for `shot.py`: fills the travel book in memory, opens it and checks that the areas fit, that every line is a whole number of rules high and that no name is cut off; `&pad=1` walks it with a stand-in gamepad. | `python tools/shot.py --port 8101 --path "/?daerah=jogja" --js @tools/cek_buku.js --load 90` |
| `cek_roda.js` | Probe for `shot.py`: each wheel of two bikes close, standing and turned, with the difference of the two pictures, to see which parts turn. |
| `cek_kaki.js` | Probe for `shot.py`: walk mode in six pictures (stopped, off the bike, walking, the walker from the front, the selfie of photo mode, on the bike again), with the prompts, the distances walked and the frame time on foot and on the bike. `&malam=1` for night. |
| `jaket_kaki.py` | Bakes `assets/models/kaki_<jacket>.jpg`, the coat of the rider on foot in the picture of each jacket: a ray from every pixel of the sitting rider's coat to the jacket model around it finds the place in the jacket's picture. `--lembar <file>` puts the five results on one sheet. Needs `numpy`, `scipy` and `Pillow`. |
| `ikon.py` | Makes the site and app icons (`assets/ikon*.png`, `ikon.svg`) from the motorcycle of Noto Emoji: `python -P tools/ikon.py <folder with the downloaded SVG and PNG> jalan-desa/assets`. |
| `jaket_cat.py` | Paints the pictures `assets/models/jk_<key>.jpg` of the eleven repainted jackets (`python tools/jaket_cat.py [key ...]`, without `-P`): every pixel gets its place on the cloth, so panels, stripes and pockets are written in metres. |
| `jaket_gambar.py` | Draws `assets/ui/jaket.webp`, the sheet of jacket pictures of the start menu (4 x 4 tiles of 192 px, in the order of `COATS`), from the running game (`--port`). |
| `naked.py` | Builds `p_naked.glb` (Max-Tor 09) from the frozen copy `tools/naked_asal.glb`: the angular headlamp, the indicators, the default colours. The other builders keep taking their donor parts from that copy. |
| `nmax_kaca.py` | Mends eight faces inside the windscreen of `p_nmax.glb` that were lit from the wrong side; run again after anything writes that file anew. |
| `helm.py` | Bakes `assets/models/w_helm.bin`, the rider's helmet for the rider on foot: taken from `rl_vino.glb`, placed on the head of pedestrian model 2 by matching the two heads, and turned level. `--gambar <file>` draws it from three sides. Needs `numpy`, `scipy` and `Pillow`. |
| `helm_jenis.py` | Bakes the other helmet kinds `assets/models/w_helm_<klasik, half, bogo>.bin` from three downloaded models (`--sumber downloads/helm`), fitted to the head of pedestrian model 2 in the byte layout of `w_helm.bin`; `--menu` draws the menu tiles `assets/ui/helm.webp`, `--gambar <folder>` check sheets. |
| `cek_badan.js` | Probe for `shot.py --js @`: the timing of head, body and bike in a bend and of the crouch against the throttle, stepped by hand with a made-up input. |
| `cek_bantu.js` | Probe for `shot.py --js @`: full throttle with the riding help on, stepped by hand: speed, share of steps off the road, falls and weaving per place. Compare before and after a change to the lean. |
| `cek_setir.js` | Probe for `shot.py --js @`: the front end of eight bikes a sheet, grey with the corners that turn in red, or with `&lihat=belok` turned with the rider (`motor=semua&halaman=N` goes through all bikes). |
| `cek_setir.mjs` | Without a browser: the pieces of a bike that turn with the front end and those that nearly do, with their boxes (`node --import ./tools/offline/hook.mjs tools/cek_setir.mjs <bike or kind>`). |
| `cek_helm.js` | Probe for `shot.py --js @`: a sheet of helmet kinds on riders, passengers or figures on foot. |
| `cek_foto.js` | Probe for `shot.py`: the own bike in photo mode with the lamps on and off, by night and by day. | `python tools/shot.py --port 8101 --path "/?x=1" --place malioboro --w 1920 --h 1080 --js @tools/cek_foto.js --load 90` |
| `cek_peta.js` | Probe for `shot.py`: measures the right column of the map screen and walks the island groups and the area buttons with a stand-in gamepad. | `python tools/shot.py --port 8101 --path "/?x=1" --js @tools/cek_peta.js --load 90` |
| `cek_halang.js` | Probe for `shot.py`: tests every road sample of one region in both lanes with the game's own collision test and lists what stands in the road (a pier made solid without a height, a rail across a bend). | `python tools/shot.py --port 8101 --path "/?d=sumbar" --js @tools/cek_halang.js --load 90` |
| `cek_tembok.js` | Probe for `shot.py`: rides into the stone walls below cut slopes (table `TEMBOK` of `world.js`, tested in `collide()` of `main.js`), fast and slowly, and reports how far the bike got. `max` must end between 0.8 and 0.85 m outside the shoulder where the wall was reached, `jatuh` only in the fast run. | `python tools/shot.py --port 8101 --path "/?d=sumbar" --js @tools/cek_tembok.js --load 90` |
| `psa.py` | Takes the eight pictures of the safety screen (`assets/psa`) anew from the running game: the first bike and rider, a fixed place and hour, one camera per picture. | `python tools/psa.py --port 8101 --pasang` |
| `cek_jadwal.js` | Probe for `shot.py`, or without a browser through `offline/lalin.mjs`: do two riders see the same traffic? Two `Traffic` objects on one clock, side by side, apart, one arriving later, at different frame rates and densities, one blocking the road. Prints how many vehicles both have, wrong types (must be 0) and the distance between the two copies of a vehicle. | `node --import ./tools/offline/hook.mjs tools/offline/lalin.mjs "d=toba&s=900&menit=3"` |
| `cek_serempak.mjs` | Checks the shared clock and weather of online mode (`cuaca.js`, `serempak.js`) without a browser: the same answers for the same shared time, WITA one game hour ahead, the shares of rain as offline. | `node tools/cek_serempak.mjs` |
| `cek_putaran.js` | Probe for `shot.py`: rides one lap of a region with auto steer in a minute or two and reports where the bike left the ground, fell or stood still. `&balik=1` rides the other way. | `python tools/shot.py --port 8101 --path "/?d=toba" --js @tools/cek_putaran.js --load 90` |
| `kendaraan.py` | Converts a downloaded glTF vehicle (a folder in `downloads/kendaraan/`) to the two files the game loads: a `.glb` with two detail levels and one picture. The models and their settings are listed at the top of the script. Traffic motorcycles (`m_`) get the rider of an existing one, or one from `tools/pengendara/`; the same motorcycle for the player (`p_`) comes without a rider, with more triangles and a larger picture. A wheel whose spokes were only a picture can get the spokes of the other wheel (`respoke`). Needs `numpy`, `scipy` and `Pillow`. | `python tools/kendaraan.py m_cub p_cub kiri` |
| `kendaraan.html` | Page that shows converted vehicles as the game draws them: near level from two sides, far level with a traffic colour, from above. Needs a running server. | `http://localhost:8080/tools/kendaraan.html?m=m_cub,kiri` |
| `lengan.py` | Fits a rider to another motorcycle: moves the hands to its handlebar (the arms follow, body and legs stay), and can scale and lift the rider. Changes the rider, its jackets and the rider of the first small game together. `--look` prints where hands and grips are. Needs `numpy` and `scipy`. | `python -P tools/lengan.py vino ola --hand 0.06 0.096 0.05` |
| `catatan.py` | Renders the pictures of these notes. | `python tools/catatan.py` |
| `runtest.ps1` | Test run of the **original** game in headless Firefox with `?test`. Out of date, see below. | `powershell -ExecutionPolicy Bypass -File tools/runtest.ps1 -Seconds 40` |
| `testserve.ps1` | Server for `runtest.ps1`: serves the game for a limited time and writes what the page posts to `/log` into a file. | `powershell -ExecutionPolicy Bypass -File tools/testserve.ps1 -Seconds 90` |

`runtest.ps1` opens the start page with `?test`. That test mode belongs to the original game, which is now `lama.html`; the present `index.html` does not have it. The script would need the new address, and Firefox, before it is of use again.

## 7. Making the pictures again

    python tools/catatan.py                  # all of them
    python tools/catatan.py waktu_tabel      # only one

Every picture in `docs/img/` has a page with the same name in `docs/gambar/`. The size and the file type stand in the head of the page. No server is needed.

Two things are **not** made again by this command:

- **The game pictures** in `docs/gambar/shots/`. They were taken with a free camera in the running game. To replace one, save a new picture under the same name.
- **The data in the pages.** It is a copy. When the street map, the lamps, the time table or the shop table change, the pages need new data. The two pictures of the shop sheet in `shots/` (`toko_lembar*.png`) are cut from the canvases of `shopSheet()`. A comment at the top of each page says where its data came from.

## 8. Online mode

The server is in `server/`; its README has the messages, the frame layout and the limits. The game never waits for it.

- `net.js` holds the connection and all rules, and draws nothing. `why()` gives the reason why online cannot be chosen, or an empty text. `main.js` shows it (`mpUI()`), calls `ride()` in every picture of a ride and `rest()` in menus, and shows the toast that `end()` asks for as soon as the ride is on the screen again.
- `teman.js` draws the other riders with the models and the pose code of the race opponents (`rival()`, `wear()` and `drawRider()` in `main.js`). It shows them 250 ms in the past, on a curve between two known positions, and carries on for at most 0.5 s when frames are missing. It draws the 8 nearest within 400 m. A look sent by another player is only used when its words are known.

Choosing Online in a menu does not start the session. It starts when the ride goes on, so that time spent in menus does not count.

What the page sends, because the plan counts incoming messages:

| Situation | Messages |
|---|---|
| Offline | `ping` every 100 s |
| Riding | 5 frames a second |
| Standing, or in photo mode | 1 frame every 2 s |
| Map, menu or hidden tab | 1 last frame, then none; offline after 60 s |

After a lost connection the page tries again after 5 s, 20 s, 60 s and then every 5 minutes, but not while its tab is hidden. A page that never reached a server gives up after 4 attempts, because the site may have none.

The last byte of a frame is the sender's clock. Frames that arrive in bursts are put back at the times they were sent, so the ghosts do not jerk.

Names: choosing Online first opens a small screen (`#nama`, `bukaNama()` in `main.js`) with the last name filled in, or a made-up one (an animal and a number) so that a gamepad needs no keyboard. The name is kept as `nama` in the stored settings and travels inside the look under the key `n`, with spaces as `_`, because the server only passes values of letters, digits, `_`, `.` and `-`. A name from another player is cleaned again by `rapi()` and only ever written as text: on the large map beside the rider's dot, and above the nearest riders within 90 m as spans in `#tanda` that get nothing but a transform (`tanda()`). `diArea(id)` counts the riders whose position lies in an area, the player included; the line in the HUD and the title of the large map show it, and the large map is drawn again once a second while riders are online.

The same hour and weather for everybody: while a rider is online, `waktu.js` does not count the clock or roll the rain itself. `cuaca.js` works both out from the shared time `kini()` (`serempak.js`), so every device gets the same answer and the server only sends its time once, in `ok`. A game day is exactly 24 real minutes and game midnight in WIB falls on real midnight in WIB, so 60 game days fit into a real day. `ZONA` lists the areas in WITA (one game hour ahead); all others are WIB. Each area has its own list of clouds for each of its game days, drawn with `undi()` from the same chances as offline (`HUJAN`), and the wet road is summed up from that list. Crossing into another area lets the hour and the weather run over within 3 s. The player's own hour, weather and choice of sky are put aside when going online and come back when going offline; the menu shows a line of text in their place. Check: `node tools/cek_serempak.mjs`.

The same traffic for everybody: traffic comes from a timetable (`jadwal.js`), online and offline. An area has a fixed list of slots; a slot's number decides its direction, type, colour, driver and phase, and its place on the road is a function of the shared clock (`serempak.js`). All drivers of a group need the same time for a lap, which is ridden once in advance with the driving rules of `traffic.js`, so `laju()` is used for both the table and the live vehicle. `Traffic.isi()` compares slots and vehicles four times a second: a vehicle begins at the edge of the window or out of sight, and leaves out of sight. While alive it drives by the live rules (it brakes for riders, queues and overtakes) and is pulled to its slot by `kejar()` (up to 20 % faster). The menu setting uses the slots with the lowest numbers, so a smaller setting shows a subset. Offline the clock (`Jam`) runs with the game, so a pause freezes the traffic; online it follows the server's time. Other online riders are obstacles in `lain`. `arus.js` does the same on its closed city tracks. What two devices agree on: which vehicles there are, their types and colours, and on a free road their places within a metre or two. A vehicle that is held up behind a rider or in a queue, or that overtakes, can stand tens of metres apart on two devices until it has caught up with its slot. Check: `node --import ./tools/offline/hook.mjs tools/offline/lalin.mjs "d=toba&s=900&menit=3"` (`tools/cek_jadwal.js` without a browser; several start times with `&mulai=<seconds>`, because single runs differ a lot).

To try it, run the server locally and open the game twice with `?mp=ws://localhost:8787/touring-fun-mp/ws`. `__g.net` and `__g.teman` hold the state. The online time used today is `mp` in the stored settings (`localStorage`, key `jalan-gunung`).

## 9. The travel book

The game has no goals and locks nothing. The travel book (`buku.js`, screen `#buku`) only keeps what the player has come across, so that a long ride leaves a trace.

- What counts: every place of the map screen (a place is found by riding within reach of it or by a map jump, as before), every link between two areas once it has been ridden (a tunnel or a ferry, either direction), and every circuit once a lap is finished. An area whose places are all found gets a stamp. The title (Pemula, Pelancong, Penjelajah, Petualang, Legenda Touring) follows the share of all of these: 0, 10, 30, 60 and 100 %.
- Where it is kept: the stored settings (`localStorage`, key `jalan-gunung`). `found` is the old list of place ids; new are `kapan` (day of each find), `lewat` (links), `putar` (circuits) and `km` (distance per area and bike). Distance is booked every 200 m and saved every 2 km and when the page is left.
- `main.js` builds one `Buku` with the areas from west to east and calls `temu(place)`, `lewat(from, to)`, `putar(circuit id)` and `jalan(metres)`. Each returns the news it caused (a stamp, a new title), which `warta()` queues; `hud()` shows one toast after the other.
- Where it shows: the start menu (a button with the title and the count), the map screen (button Buku perjalanan; a thin bar under every region button, a tick at found places, `n/N` beside the name on the large map, a rim on the dots of the world map), and the toast `Tempat baru: n dari N di <area>`.
- The screen works with a gamepad: up and down walk the areas, left and right scroll the page of an area, B closes. A place not yet found is listed as `???`; its note stays hidden.
- The screen looks like a school exercise book (all of it CSS in `index.html`, no pictures loaded): a cover of brown wrapping paper with a name label (the rider's name and the title), paper slips for the numbers and a small drawn picture; a left page with the areas and a right page for one area, both ruled, with a red margin line. What the rider wrote is in handwriting (Caveat, `assets/font/Caveat-latin.woff2`, loaded from the game's own folder so that it is there offline). Found things are in ink with a tick, the rest in pencil; the area on show is marked with a highlighter; a complete area has a red rubber stamp. Every line of text is one rule high (`--r`), so the writing sits on the rules.

## 10. Career mode

The start menu chooses between Santai (the game as it always was: every bike, no money, nothing to run out of) and Karier. All of the career is in `karier.js`; `main.js` only calls into it, and nothing in that file does anything in casual mode.

- What is kept: one entry `karier` of the stored settings (`localStorage`, key `jalan-gunung`), with a version number: the balance, the bikes owned with the fuel or charge of each, the bike in use, the rider's energy, what has been paid, and a ledger of the newest 50 changes of the balance. The travel book is shared with casual mode; the casual choice of bike is not touched.
- Money: whole rupiah. `ubah(amount, reason)` is the only thing that writes the balance. The career starts with one of three free bikes (`grand`, `mio`, `volta`) and Rp 500.000. Prices of all bikes are `HARGA` (juta rupiah); a bike is sold back for 60 %. The bike selection shows every bike, with a lock and the price on those not owned.
- Income so far: a place reached by riding Rp 25.000 (not by a jump on the map, and only after 150 m ridden since a jump), the first ride through a link between two areas Rp 50.000, the first lap of a circuit Rp 100.000, the stamp of a complete area Rp 250.000. The career keeps its own record of what was paid, so a place pays also when the shared book already had it.
- Distances: a kilometre of the game's roads shows and counts as 2.5 km (`NYATA` in `pindah.js`, the user's figure: Puncak to Jakarta is 22 km of road in the game and about 55 km in the world). The trip, the travel book, the day's distance on the board and every distance the career shows go through it; circuits are at their real size and are not scaled, and neither is the speedometer. Kilometres stored before 2 January 2027 were counted 1:1 and stay as they are.
- Fuel: tanks have their real size and, since that day, a real range in shown kilometres (`TANGKI` by kind of bike, `KHUSUS` for single bikes): an underbone goes about 50 km on a litre, a big tourer under 20, an electric scooter as far as its maker says. A full tank of an underbone is 200 km shown, which is 80 km of the game's roads, well over an hour of riding. Nothing is used in casual mode, on a circuit or standing. With an empty tank the engine gives no drive (`karier.mati`), and once the bike stands a panel offers a push to a shop within 400 m or the tow truck to the area's petrol station.
- Energy: one gauge for hunger and tiredness, empty after about 28 minutes of riding. Food fills it; a rest at a service point is free, adds a quarter and never lifts it above half. At zero the rider passes out and wakes at the nearest shop with a bill. It only shows (gauge, a vignette that closes in); it never touches steering or lean.
- Never a dead end: the tow and the bill after passing out can take the balance down to Rp -200.000, below that the help is free; with a red gauge and too little money the cheapest fuel or food is given on credit to the same floor.
- Service points come from the world's own data: the spots `spbu` and `mart` of every region and the places of the main map with `shop`, plus the warung of Puncak. `TITIK` says what each kind offers as a list of `LAYANAN` (icon, name, price, effect), so a later stage adds a service there. ESPEBEU: petrol, charging, rest. MAMPIRMART and the warung: food, petrol by the bottle, battery swap, rest.
- What the rider sees: a strip of three gauges in the HUD (wallet, fuel, energy), quiet when all is well, amber below a quarter, red and blinking below a tenth; panels of large buttons with an icon, a bar and a price; marks on the small and the large map (`TANDA`, drawn by `capTanda()`), where the nearest point that helps is drawn larger in the gauge's colour while a gauge is amber or red. Icons are inline SVG paths in `karier.js`.
- The bar of a gauge has the colour of its condition (`kondisi()` in `karier.js`, as `data-k`): green from a half up, yellow from a quarter to a half, then the amber and the red above. Colour and word only: what the game does about a low gauge still goes by the quarter and the tenth (`tingkat()`). The phone's front page says it in words above its tiles (`keadaan()` in `hp.js`; the user wants it seen at once, not behind a tile, and the page scrolls where both do not fit): per cent, the condition (`KONDISI`: Sekarat, Hampir habis, Tinggal sedikit, Banyak, Penuh; Bahaya, Lemas, Lelah, Masih kuat, Fit), the range left as `~80 km`, one sentence on what to do below a half (`SARAN`), and from two jobs in a row what the streak chip counts. Not on a circuit.
- The rescues (`adeganDerek`, `adeganDorong`, `adeganPingsan`) each take the start, the end and a function to run while the screen is black. The tow and the passing out are short scenes of `adegan.js` (a pickup that takes the bike to the petrol station with the rider in its cab, or, picked at random, another rider who pushes the bike along with a foot on its rear footpeg, which riders call stut; people of the place who carry the rider to a chair at the shop), about three seconds before the black and three after, skipped by any key, button or tap; `adeganK()` in `main.js` runs them and falls back to the dark screen when a scene cannot get its models. The push to a shop is the dark screen.
- The clock is moved on by a rescue or a rest only offline; online it is everybody's (chapter 8).

### Jobs and the route guide

- **Offers** (`tugas.js`): each area has three slots of offers drawn from the day and the area, so the same day gives the same offers in a fresh save and the next day others. Kinds: `paket` (a courier box to a place, also to another area), `makanan` (a food bag against a clock, half pay when late), `ojek` (a passenger, 30 % more for a comfortable ride), `beli` (buy something at a shop and bring it, the money comes back), `tolong` (a bottle of petrol for a stranded rider), `hilang` (a lost thing inside a search circle), `foto` (a picture of a place, sometimes at a given time of day). One job at a time; giving up is never the first choice on its card. Pay counts the distance ridden, so a jump on the map earns nothing. A job, its step and its way survive a reload.
- **Trade**: each area has one speciality (oleh-oleh) sold at its shops and bought dearer the farther away; a bike carries as many boxes as its luggage allows.
- **Races** pay prizes to the first three places for a fee of a tenth of the first prize; who has less pays what there is.
- **Route guide** (`arah.js`): a blue line on the minimap and the large map to the target of the job, with an arrow at the minimap's rim when the target is outside it. With little fuel or energy the line leads to help instead: amber without a job, red always. No line on circuits.
- **In the world** (`duniaT` in `main.js`): the load or the customer on the bike, the person who gives or receives, a mark above them, the lost thing with its mark. They are made within about 400 m and released beyond.
- **The parcel to another city** (`antarkota` in `tugas.js`): offered in slot 0 beside `paket` and `makanan` (about one offer in four there; the other two slots never have it), to a place two to four links away, also in an area the rider has never been to. It pays `TARIF` (Rp 1.500) for each real kilometre between the two areas (`jarakNyata` in `pindah.js`) and has no time limit. A destination is offered only when that is at least `LAYAK` (Rp 75) for each metre of the game's roads on the way: the areas are about the same size in the game while the real distances differ by a factor of eight.
  It has to be ridden. The job keeps the chain of areas reached by riding (`lalu`): an area joins when the rider comes from one already in the chain, stands within 160 m of the end of that tunnel or ferry, and has ridden more than 60 m since a jump. When the receiver's area is not in the chain, a quarter of the pay is left (`LONCAT`); going back to the last area of the chain and riding on restores it. The rule for metres ridden (`RUGI`) holds on top. List, card and HUD show the real kilometres, which shrink along the way; in the receiver's area they show the road to the receiver as for every job.
- Steady jobs inside one area bring about Rp 1.6 to 2.1 million an hour of play (the figure of the first round; its simulated ride never left the main road, so it is rough). The parcel to another city brings Rp 3.1 to 6.9 million an hour on three routes ridden by a scripted rider on the small starter bike with traffic off, 34 s charged for each tunnel or ferry and 100 s to reach the giver: Jogja to Bali 765 km, 13 minutes, Rp 1.148.000; Puncak to Jogja 540 km, 14 minutes, Rp 810.000; Banten to Sumatera Barat 1,265 km, 15 minutes, Rp 1.898.000. The parcel to a neighbouring area (80.000 + 140 for a metre) probably brings about Rp 5 million an hour (estimated, not ridden).

### Random events

- `kejadian.js`, career mode only. The first comes after 4 to 9 minutes of riding, the next 8 to 15 minutes after one ended or was ignored; never two at once. None starts at a standstill, on foot, on a circuit, during a rescue, with fuel or energy at 12 % or less, or during an ojek job or one with a clock. Ignoring one costs nothing, and none ever takes money.
- **Jambret**: a person beside the road has a mark above them and a snatcher on a motorcycle pulls away (44 to 53 km/h, slower in bends, so the smallest bike can hold him). The player only follows: within 60 m for 40 seconds in all fills the bar in the HUD, then he stops and drops the bag; it is picked up by stopping beside it and brought back to its owner for Rp 150.000 to 250.000. More than 250 m behind for 15 seconds, or 3 km, and he is gone. Touching him ends the event without pay and shows one safety card. There is no ramming and no fight.
- **Temuan**: a wallet at the roadside, brought to its owner some hundreds of metres on (Rp 50.000 to 100.000). **Tumpangan**: somebody asks for a lift of 1 to 2 km (Rp 40.000 to 120.000), only on a bike with a passenger seat that is free.
- The snatcher is one more instance of a traffic motorcycle with its rider, an object of his own outside the traffic: he keeps to the left edge, slows behind what is in his way, and costs two draw calls.

### Dealers and the garage

- In career mode bikes are bought and sold at a dealer in the world, not in a menu. The action prompt on a dealer's forecourt opens the bike screen with every bike and its price; buying takes one confirming press and the new bike is ridden away with a full tank, the old one stays in the garage. Selling gives 60 %, never the last bike. With an empty tank the help panel comes first.
- The bike button of the start menu is the garage: only owned bikes, with colours, modifications and luggage, and one line with the dealer icon that gives the distance to this area's dealer or names the nearest area that has one.
- Casual mode knows neither: its bike screen shows every bike as always and a dealer gives no prompt.
- The switch Santai / Karier stands at the right of the start menu by the coffee button, two halves with an icon each, with the balance in career.

### Welcome, first bike and the showroom

- Choosing "Karier" without a career shows one card with four pictures (work pays, the tank runs out, the rider tires, help always comes), then puts the rider at the dealer of the main map behind a dark screen and opens the bike screen with the three free starters. A panel at the side compares the bike in view: range, cost per 100 km, time to fill, price, and one line on the trade-off. Choosing books the start money once and the ride starts there; backing out puts the rider back, in casual mode, with nothing saved. The dealer's normal screen shows the same panel.
- A dealer near the rider (150 m, released beyond 220 m) shows three real bike models of three kinds on its platform and two of them outside, picked by the area's id from the bikes with a price. The cut-out silhouettes stay as the far level, as the fallback when a model cannot be fetched, on the lowest graphics levels and in casual mode. The models have their own materials and share mesh and picture with the player's copy when that is loaded; no light is added.

### Jumps by map

- In career mode a jump from the map screen is travel and costs money; in casual mode it is free as ever. An area is known when the rider is there or the travel book has a place found there, a link ridden to it or kilometres ridden in it. Places of an unknown area show a lock, and so does a place not found yet in a known area, with the road within 250 m of it: the rider has to ride there once.
- The price is what the fuel or the charge for the kilometres costs on the bike in use, plus the fare of every ferry on the way. Inside an area the kilometres are those shown (the game's road at the scale `NYATA`); between areas there is no road in the game, and the real road distance counts as it is (`KM` in `pindah.js`, approximate). Jogja to Bali, 765 km, costs an underbone about 15 litres. The tank and the rider's energy are not changed by a jump.
- Too little money, a debt, an empty tank or a flat battery: the price is amber and nothing happens. That is no dead end: riding, the push and the tow go on, on credit if need be. A tap on the large map shows the price first and jumps on the second tap.
- Free as before: the tow, the push, passing out, the jump to the dealer in the welcome, races and practice from the menu, leaving a circuit by its gate. Riding onto a ferry costs nothing.

### The phone

- One menu for the career, shaped like a phone: Kerjaan (the jobs on offer; taking one puts its way on both maps), Dompet (balance and the last bookings), Motor (fuel, range, energy), Cari (nearest ESPEBEU, shop, dealer; choosing one puts a way to it on the maps until arrival), Bantuan (push and tow, with the gauge in the red), Akun. It opens with its HUD button, key I, Select of a gamepad (Start is the map and the menu; in casual mode Select is the map too, as before), and from the map screen and the start menu. Opening it stops the bike.
- "Karier baru" on the profile screen, and in the phone's Akun page for a player without an account, asks twice and then wipes the career only (`karier.hapus()`): the travel book stays, so do the known areas. The welcome follows. With an account the empty career replaces the cloud save, unless another device played on since the last sync: then the choice screen decides.
- The profile button of the start menu shows the account's name, else the online name, else "Masuk".

### What a job says

- Every offer carries the giver's request as a sentence made from its data (`cerita` in `tugas.js`): the destination, the thing lost and the place nearest to where it lies, the thing to buy and what it costs, the hour of a photograph. The request stands in the phone's list; with a second sentence about the rule of that kind of job it stands on the job card and, for eight seconds after the job is taken, at the top of the ride. After that it is found again on the phone, under Kerjaan, on the running job.

- **Cards and notes** (`ucap.js`, made by `tugas.js` as `karier.ucap`), because jobs began and ended without a word. A card (`buka({ ikon, siapa, teks, lagi, upah, tombol, run })`) is a small panel low on the screen with who speaks, one or two sentences and one button; A, Enter, a tap, B and Escape all press it, the bike stands and the job's clock waits. It returns false when it cannot open (a scene, a rescue, a fall, another screen): the caller keeps its state and asks again. A note (`catatan()`) stands at the top for some seconds and never stops the ride.
  A card comes: at the giver of a job taken from the phone (the request and the rule, "Siap"; the job and its clock start after the button); when a lost thing is found, with how the rider knows whose it is (a tag on the keys, a card in the wallet, a name in the helmet; the telephone number is always written `0812-xxxx-xxxx`); and as thanks at the end of a job or of a road event that went well, by kind and by how it went, with the pay. The pay effect plays after the button. A note comes at every step with a new target ("Antar obat ke yang menitip di Jatiluwih"), and at the turns of a road event: the snatcher pulls away, drops the bag, the bag is picked up, he got away; a wallet ahead; somebody needs a lift.
  Across a reload: the card at the giver comes again there; `ketemu` (thing found) and `usai` (job done, pay not booked yet) are kept with the job, `karier.s.titip` with the pay of an event; the button books the pay and closes the job in one step, so nothing is lost or paid twice.
- The shop of a `beli` or `tolong` job carries a mark 5.8 m above its forecourt while the thing is still to be bought (`sinkron()`; made within 350 m, released beyond 450 m). Before 2027-01-02 no shop had one.

### Effects

- Career mode answers what was earned with a short effect: the wallet's number rolls with a coin tick or a cash-register ring by the amount, spending gives a dull thunk, a finished job shows its pay line by line and a stamp, filling and eating tick the bar full, and rare moments (a bike bought, a place found, a new rank, an event ended well) get a card or a banner. Jobs in a row without a fall, a late delivery or a cancel show a chip `x2`, `x3` beside the wallet; it changes no pay.
- Money shows first as its sum under the wallet, green with a plus or red with a minus, large, for 0.6 s; then the sum shrinks up into the wallet while the number rolls and the sound plays.
- One effect per event, in the HUD's corners only; bookings within two seconds merge into one roll and one sound; every sound stays below the engine. The setting `Efek` (full, sparing, off) is in the graphics tab in career mode; a system that asks for reduced motion starts sparing. Casual mode has none of it.

### Performance parts: Bengkel Modif

A bike of the career can be made faster instead of being replaced, in the way a career car is tuned in an arcade racing game while the free mode cannot. Casual mode always rides stock. The screen takes its layout and feedback from The Crew 2's vehicle and parts screens (one large index number, parts as tiles with level pips, bars that show the change before buying); nothing is copied.

- Tables and arithmetic are in `bengkel.js`; the career's methods are `modOf`, `spek`, `hargaMod`, `pasangMod` in `karier.js`; the tab is in `pilih.js`. Parts are kept per owned bike as `karier.s.punya[k].mod = { mesin, otak, napas, gir, energi, ban }`: whole numbers 0 to 3 (`gir` 0 to 2), a part at 0 is left out, no parts means no `mod`. `rapi()` writes it in a fixed order, because the cloud save compares saves as text.
- `setelan(k)` gives the numbers a bike rides with. In casual mode and for a bike without parts it returns the row of `BIKES` itself; with parts an object whose prototype is that row, with `top`, `acc`, `flick`, `maxLean` replaced and `basah` added. It is built again only when the parts, the bike, the mode or the save change. Every riding site of `main.js` (physics, lean limit, race opponents, HUD, dial, sound) reads through it. The race opponents are made from the player's numbers, so a tuned bike meets a field as fast as itself.
- Six parts with the levels Street, Pro and Ultimate (a quarter, 60 % and all of the part's effect, `BAGI`). Full effects: `mesin` top speed +30 %, acceleration +25 %, range -18 %; `otak` +8 %, +20 %, -6 %; `napas` +22 %, +5 %, -8 %; `gir` is a choice of three (Standar, Tarikan: acceleration +12 %, top speed -8 %, Napas panjang: top speed +8 %, acceleration -10 %); `energi` capacity +60 %, acceleration -6 %, agility -5 %; `ban` lean limit +6 %, agility +8 %, and half the losses of a wet road (`basah` multiplies the wetness in the physics step).
- The gains of top speed and acceleration are multiplied by how far the bike is below the best stock bike (`ruang()`: 1 for the slowest, 0 for the fastest), and the result is cut at the stock maxima (`SKALA`, computed from `BIKES` by `siapBengkel`). So the Setrum 401 goes from 60 to 111 km/h as its number, and the fastest bikes gain nothing from engine parts. A stock bike does not reach its number: the drag of the physics step holds it below its `top` (Setrum 401: 56 of 60 km/h, the fastest bike 168 of 202). A fully built bike does reach its number, as the user asked (Setrum 401: 111 km/h), but never more than the fastest stock bike really reaches (`SKALA.LAJUMAX`): `rakit()` gives the share of the possible top-speed gain that is fitted, and with it `topGas`, which stands for `top` in the drive term of the physics step only. `imbang()` is the speed where drive and drag meet; its two drag numbers repeat those of `main.js`.
- Range and tank follow the parts through `karier.spek()` (fuel use, fill price, jump price, the phone's bike page); the exported `spek(k)` stays stock, for bikes that are not owned. Fitting a tank or battery keeps the litres or kWh on board.
- Names follow what Indonesian workshops fit (porting, bore up, stroke up; piggyback and racing ECU; filter, slip-on, full system; sprockets or CVT rollers; for electric bikes dinamo, controller amps, pack voltage, second battery). The brands are invented: Jukkon, Waxiw, Umah Racing, Prolinir, Kawahira, Tri-S, Jauhdriver, KuEs.
- Prices: a level costs 8, 15 and 30 % of `dasar()`, which is the bike's price in `HARGA` up to 30 million and the square root of 30 times the price above it; a change of gearing costs 5 %, back to Standar nothing. All parts of the Setrum 401 cost Rp 13.5 million. No credit. A level is never taken out again. Selling the bike returns 60 % of bike and parts. The booking's reason is `bengkel`. The net worth sent with a cloud save counts the parts at their price as new, so that selling a built bike does not look like money from nowhere.
- One index number per bike (`indeks()`: half top speed, three tenths acceleration, two tenths agility, each against the stock maximum, times 1000).
- The tab exists in career mode for an owned bike: buying at a dealer, looking only in the garage. With keys or a gamepad the arrows walk parts and levels and a second press buys; by touch a tap looks and the large button buys with a second press. Fitting rolls the index and plays one sound (`meriah.js`), under the setting `Efek`.
- Nothing wears: the user wants no upkeep beyond fuel and the rider's energy.
- Left for later: brakes with regeneration (braking is one constant for all bikes today), suspension, light parts, a fast charger, dealers that specialise, parts visible on the model.
- Check: `tools/cek_bengkel.js` (in the set `karier`); `?lihat=biaya` measures the cost of a picture.

## 11. Accounts and the cloud save

An account is a name and a password, and exists only to carry a career from one device to another. The game never needs one: local storage stays the truth, nothing waits for the server, and without an account the game asks the server nothing.

- **Server** (`server/akun.js`, D1 database `touring-fun-akun`, binding `DB`): routes under `/touring-fun-mp/akun/`. Passwords and the recovery code are PBKDF2-SHA256 hashes with a salt each; a session is a random token sent as `Authorization: Bearer`, stored as its SHA-256, no cookies. Without the binding or without the tables the routes answer 404 and the rest of the Worker runs. A name that another visitor rode under lately cannot be taken by a sign-up (asked once of the `Dunia` object). Limits per address: 20 sign-ups an hour, 40 logins in 10 minutes; 2000 new accounts a day. A save is at most 32,768 bytes (a full one is about 17,000).
- **Game** (`akun.js`: the requests; `simpanan.js`: the rest). The save is one text with sorted keys: the stored `karier` entry and the travel book. `putuskan()` compares short hashes: the same text, nothing; the server holds what this device last sent or took, send; nothing changed here and the server is newer, or this device is empty, take it quietly and only in a menu; anything else, the choice screen with both saves side by side (money, bikes, places, km, time), which waits for the start menu or the map. The copy not picked is kept for one undo.
- **When it sends**: `store.set` is wrapped, so a write of the career or the book marks the save as changed; it is sent at most every 5 minutes and once when the page is hidden or left, never during a rescue. An hour of riding makes about 11 requests, standing still none.
  A booking of the balance is sent sooner (`uangGerak()`, a wrapper round `karier.ubah`): 10 s after the last booking, and not sooner than 60 s after the previous send of any kind, so five bookings in a minute are one request. An hour of play with jobs makes about 16 to 28 requests, 60 at most. Saves are not compressed: D1 counts rows, not bytes, and a copy of the game from before could not read a packed save.
- **Money stays single-player**: the server keeps net worth and km with a save only to set a quiet flag on an account whose worth grows faster than `HARTA_JAM`; nothing of it is shown anywhere.
- **Edited saves**: the balance stays between the debt floor and `BATAS` (Rp 99.999.999.999, `karier.js`), in `ubah()` and when a save is read (`batasi()`, which also bounds the ledger, the counters and the kilometres). The server stores a net worth inside plus or minus 1e11 and still refuses one that is not a number. The short form of a sum shows billions as `M` (miliar).
- The mark on the account button is the whole state: grey (no account), green (saved), amber (changes waiting or no connection), red (a choice or a login is needed).
- **Inviting friends** (`simpanan.js` from `mulaiAjak` on; server: `POST ajak`, `POST ajakjadi`, table `ajakan`; rules and limits in `server/README.md`, "Inviting friends"): an account's link is `https://vmasdani.my.id/touring-fun/?ajak=<name>`, shared from the profile screen in career mode. A device that opens it before anything was ridden on it keeps the invitation in the stored entry `ajakan`; the newcomer gets Rp 100.000 at the first ride of a new career, the inviter Rp 250.000 once the newcomer has finished a first job, at most three rewards a day (further ones move to the next days). The game books the money through the career's ledger with the reason `ajak`, while riding, so that the wallet's effect shows; the server never books money, it only tells which rewards wait.
  A reward and its id are one write of the career (`karier.s.ajak`; 0 is the newcomer's own bonus), every save sends those ids, and the server strikes a reward off only when that very save is stored: a crash in between neither loses nor doubles it. The amounts are `AJAK` in `simpanan.js` and in `server/akun.js`, which also has the cap. Without a network all of it waits and shows nothing. Casual mode shows none of it.
  What a cheater can still do: a private window or cleared storage is a new visitor, so the cap is the bound (Rp 750.000 a day, single-player money). Not tested: the share sheet of a real phone, and a home-screen app with its own storage (an iPhone), where the invitation is probably lost.

### The career on the owner's statistics page

- The visit message `st` carries four optional fields from `karier.statistik()`: `ks` seconds ridden in the career, `kb` the bookings of the visit by reason (`{ reason: [times, rupiah] }`, tallied in `ubah()`, so a new reason shows by itself), `kt` tows, pushes and faints, `kp` the step of the balance, the bikes owned and the levels of the parts on the bike in use. They say how the visit stands so far; casual mode sends `ks: 0` only. No extra message and no extra row.
- A player can edit all of it, so the page uses the server's clock for time, medians and distributions for the rest, and leaves a visit out of the money sums when it claims more than riding makes (`lebih()` in `server/stats.js`: income without sold bikes above 5 million plus 40 million an hour, or spending or sales above that plus 100 million, `DAGANG`). The count of such visits is shown.
- The section "Karier" shows the career's share of ridden time and its players per day, money per career hour by reason (income and spending apart: this is what pay and prices are tuned with), jobs and rescues per hour, balances, bikes owned and part levels by the newest visit of each player, and from the accounts their number, the flagged ones and the median net worth. Fields, tables and bounds: `server/README.md`.
- A text message over 1,200 characters is dropped by the Worker without a word (600 before 2027-01-02): the game keeps `st` within 600 and leaves the smallest sums out first.

## 12. Music

- The music page has two sources. Radio plays a station's own stream from its server with a plain audio element: a default list (`STASIUN` in `radio.js`, each station's terms read first), favourites, the last ones played, and a tuner that searches the Radio Browser directory by name, genre or country. The first entry of the genre classical is the game's own playlist of free recordings, streamed from a storage bucket. YouTube plays a link the rider pastes, as before.
- The music button with nothing set up starts the first default station. Nothing is fetched from a station, the directory or YouTube before the rider asks for music, and nothing starts by itself unless the rider switched on "lanjut saat berangkat". A station that does not start turns red and the next can be tried.
