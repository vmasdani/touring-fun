# Touring Fun: Build Plan

A low-poly browser game about touring by motorcycle through a miniature Indonesia (Java, with small Bali and Lombok islands). The goal is relaxed, GTA-style exploration with your own radio playlist, and Crew 2 / Motorfest-style cruising, with Indonesian roads, weather, stops and landmarks.

## Status (2026-11-24)

Phases 1–9 are built at a first-pass level and run at 60 fps in headless Firefox (about 550k triangles, about 200 draw calls). Run `powershell -ExecutionPolicy Bypass -File serve.ps1` and open http://localhost:8080.

- **User decisions:** no fuel at all (Crew 2 style). Traffic is low on mountain passes and moderate in and near towns (cap = 4 + up to 14 near a town + 6 on Pantura, scaled by the Traffic setting). Day/night cycle is in (24 min default, settings change it).
- **Built:** whole Java ring road (Pantura, Pansela, Ujung Kulon), passes (Dieng, Wonosobo–coast, Kledung–Jogja, Prambanan–Gunungkidul, Puncak–Bandung–Kawah Putih, Citorek, Bromo), Bali loop + Bedugul, Lombok loop, 2 ferries, 16 towns, stops (warung, SerbaMart, TokoMart, Bensinku SPBU) with rest screen, landmarks (Borobudur, Prambanan, Candi Arjuna, Tugu, Monas, Gedung Sate, Tanah Lot, Ulun Danu, GWK, candi bentar gates, viewpoints), smoking Merapi/Semeru, crater lakes, sunny/foggy/rain + local highland mist, minimap, region banners, fast travel map, radio (YouTube/Spotify), photo mode (FOV, filters, poses, screenshot), synthesized engine audio (Supra 4-speed, PCX CVT), horn.
- **Dev test:** open `/?test` with a server that accepts `POST /log` (status, errors and screenshots are posted there). The normal `serve.ps1` ignores it.
- **Not done / ideas:** real CC0 bike models (primitives used instead), wet-road look, traffic giving way at junctions, more passes (Kopeng/Selo, Semeru), Suramadu bridge.

- **Update (realism pass):** the user asked for realistic graphics instead of flat low-poly. Now PBR materials with ACES tone mapping, image-based lighting from the sky shader (PMREM every 2.5 s), bloom (EffectComposer), CC0 textures from Poly Haven (triplanar world-space mapping, terrain blend of grass/rock/soil/sand/ash), leaf-card trees painted from an ambientCG leaf scan with wind sway, grass tufts, PBR water with normal map. Settings > Graphics = Realistic / Fast.
- **Models:** Poly Pizza GLBs (bikes: Bebek/Matic/Sport, Quaternius rider posed with CCD IK, traffic cars). Users can drop their own bike GLBs in `assets/models/custom/` (see README there).
- **Dev tests:** `tools/runtest.ps1 -Query 'test'` (also `test&gallery`, `test&traffic`) runs headless Firefox and writes screenshots to `tools/out/`.

This document was the original hand-over plan.

---

## 1. Decisions already made (don't re-ask)

| Topic | Decision |
|---|---|
| Platform | Desktop browser. **Keyboard + gamepad** (Gamepad API, standard mapping). Mobile not needed. |
| Art style | **Low-poly, flat-shaded**, vertex colors. Least effort. Free CC0 assets where possible, otherwise primitives. |
| Map | **Hand-placed fixed road splines** on one miniature Java map (like The Crew 2's miniature USA, but much smaller). **Procedural decoration** (trees, houses, poles, guardrails) placed with a fixed seed. No infinite procedural world. |
| MVP | One route: **a misty mountain pass that descends to the coast**. Build it in global map coordinates so the work carries into the full map. |
| Bikes | Honda **Supra X 125** (moped/bebek) and Honda **PCX** (scooter). |
| Rider | Jacket + jeans, full-face helmet with a dark visor, **no face**. |
| Weather | Sunny / Foggy at minimum. |
| Music | Player pastes **YouTube playlist** links (main option) or **Spotify** links (embed). Switch stations GTA-style. |
| Stops | Optional: minimarket (Indomaret/Alfamart-*inspired*), warung, pom bensin. |
| Branding | Use **made-up names and generic colors**. No real logos or brand names (Indomaret, Alfamart, Pertamina). |

## 2. Environment facts (checked 2026-11-24)

- **Node.js is NOT installed. Python is NOT installed.** `rtk` 1.2.1 is installed.
- Shell: Windows PowerShell 5.1.
- Pick one approach:
  - **A (recommended, zero install):** no build step. ES modules plus an `importmap` that loads Three.js from jsDelivr, pinned to an exact version (e.g. `three@0.170.0`). Serve locally with a small PowerShell `HttpListener` script (`serve.ps1`), because ES modules don't load from `file://`.
  - **B:** `winget install OpenJS.NodeJS.LTS`, then Vite. Only worth it if bundling or TypeScript becomes necessary. Ask the user before installing.

## 3. Tech stack

- **Three.js** (pinned version). Includes `Sky` and `Water` from `three/addons`, `GLTFLoader`, and `BufferGeometryUtils`.
- Arcade bike handling. **No physics engine.**
- Gamepad API (built into the browser).
- YouTube IFrame Player API (`https://www.youtube.com/iframe_api`) for the radio.
- Spotify: a plain `open.spotify.com/embed/...` iframe. It plays full tracks only if the user is logged into Spotify in that browser; otherwise it plays 30-second previews. The Web Playback SDK needs Premium plus OAuth, so skip it.
- Save settings and stations in `localStorage`.

## 4. File layout (approach A)

```
touring-fun/
  index.html          importmap, canvas, HUD/DOM overlay, radio iframe container
  serve.ps1           local static server (HttpListener on http://localhost:8080)
  src/
    main.js           bootstrap, game loop, state
    input.js          keyboard + gamepad merged into one action state
    world/
      map.js          island outlines, volcano list, region definitions (data)
      roads.js        road splines (control points) + ribbon mesh + markings
      terrain.js      chunked heightfield: island mask + volcanoes + noise, flattened along roads
      scatter.js      seeded instanced decoration per biome
      landmarks.js    low-poly landmark builders + placement
      stops.js        minimarket / warung / SPBU builders + interaction zones
      water.js        sea plane
    bike/
      bikes.js        bike specs (Supra X, PCX) + model loading / primitive fallback
      rider.js        rider model (primitive or CC0) + lean
      controller.js   arcade riding model
    camera.js         chase cam + photo-mode free cam
    weather.js        sunny / foggy (later: rain, time of day)
    audio.js          engine loop with pitch from RPM/speed, ambient sounds
    radio.js          YouTube/Spotify stations, switching, station-name popup
    ui.js             HUD (speed, station, region name, prompts), menus, photo mode
  assets/
    models/           downloaded GLB files (one folder per source, with LICENSE.txt)
    audio/
  CREDITS.md          every third-party asset: source URL, author, license
```

## 5. Map design: miniature Java (+ Bali, Lombok)

- Real Java is about 1,000 km. The miniature is about **16 km wide (west to east) × 3–4 km tall**, plus Bali and Lombok to the east as small islands. Riding at about 80 km/h covers the whole map in roughly 12–15 minutes.
- World units: 1 unit = 1 m. +X is east, +Z is south.
- Island outlines are hand-drawn polygons in `map.js`. Terrain height combines:
  - island mask (falls below sea level outside the coast)
  - volcano cones (Gaussian/cone bumps at listed positions)
  - low-frequency noise for hills
  - **flattening along the road corridor**, with cut slopes and stone retaining walls where the road runs into a hillside

Regions, west to east (approximate placement on the miniature):

| Region | Inspired by | Feel |
|---|---|---|
| Banten | Citorek, Anyer coast | Foggy hills, narrow winding road, rice terraces |
| West Java | Sukabumi / Ciletuh, Puncak, Bandung | Cliff coast, tea plantations, pines, fog |
| Jakarta (small) | city center | Flat, a few blocky buildings |
| Central Java | Dieng, Kopeng, Magelang, Jogja | Tea hills, mist, retaining walls, rice fields |
| East Java | Bromo/Semeru, Banyuwangi | Volcanic sand sea, savanna |
| Bali | Uluwatu, Bedugul, Kintamani | Sea cliffs, palms, temple gates (candi bentar) |
| Lombok | Mandalika, Senggigi, Rinjani | Turquoise coast, open bends |

Road network:

- **Pantura**: a flat, straight-ish trunk road along the north coast, with trucks.
- **Pansela**: a curvy south-coast road with cliff sections (Sukabumi, Gunungkidul and Pacitan feel).
- **3–5 mountain passes** linking north and south (e.g. Puncak, Dieng, Kopeng/Selo, Bromo).
- Bali and Lombok each get a **coastal loop plus one mountain road**.
- **Ferries** (Ketapang–Gilimanuk, Padangbai–Lembar): a trigger zone at the pier, then a fade to black and a teleport. Don't simulate the boat.
- Junctions: keep them simple. Overlap the road ribbons and put a flat asphalt disc under the joint. No real intersection geometry.

### Landmarks (low-poly, mainly for photo mode)

Build each one from primitives in `landmarks.js` (boxes, cylinders, stacked stepped pyramids). Every landmark gets a small parking or viewpoint area.

| Landmark | Region | Low-poly approach |
|---|---|---|
| Monas | Jakarta | Tall tapered obelisk + gold flame + square base |
| Kawah Putih / tea fields | West Java | Pale turquoise crater lake |
| Gedung Sate | Bandung | Box building + stacked "skewer" spire |
| Borobudur | Central Java | 9 stepped square terraces + bell stupas (instanced) |
| Prambanan | Central Java | Cluster of tall, pointed stacked towers |
| Dieng / Arjuna temples | Central Java | Small stone candi, misty plateau |
| Tugu Jogja | Jogja | White column with a pointed top at a roundabout |
| Bromo + Semeru | East Java | Crater cone in a flat sand sea, smoking Semeru behind |
| Suramadu bridge (optional) | Surabaya | Cable-stayed bridge stub |
| Tanah Lot | Bali | Rock in the sea + pagoda (meru) roofs |
| Ulun Danu Beratan | Bali | Multi-tier meru on a lake |
| GWK statue (simplified) | Bali | Big abstract figure on a hill |
| Rinjani + Mandalika coast | Lombok | Big volcano + crescent beach |

## 6. Road look (from the user's reference photos)

- Two lanes. Dark asphalt with a **white edge line** and a **yellow center line** (solid on bends, dashed on straights).
- Concrete curb/edge painted in **black and white segments**. Small concrete **km posts** (patok) with a red or yellow top. Steel W-beam **guardrails** on the drop side of bends.
- **Stone retaining walls** (grey blocks) on the cut side in the mountains. Street lamps with single curved arms. Leaning power poles with sagging wires (a single line mesh is fine).
- Coast roads: cliff on one side, sea on the other, warung roofs (zinc/tarp) along the roadside (reference 3).
- Biome scatter:
  - highlands: pines, tea bushes (rounded hedge rows), cabbage fields
  - lowlands: rice terraces (stepped flat green/water planes), banana trees, coconut palms, red-roof houses
  - coast: palms, beach sand

## 7. Riding model (arcade)

- Inputs: throttle 0..1, brake 0..1, steer −1..1.
- `speed += (throttle * accel(speed) - brake * brakeForce - drag * speed²) * dt`. Off-road: more drag, lower top speed.
- `yawRate = steer * turnRate(speed)`. Turning is sharper at low speed and gentler at high speed. Lean angle `≈ atan(v * yawRate / g)`, clamped to about 40°, with smoothing.
- The bike sits on the terrain: raycast the heightfield (or sample the road mesh) under each wheel to get height and pitch.
- No crashing in the MVP. When the bike leaves the walkable area, push it back gently.

Bike specs (tune for fun, not realism):

| Bike | Top speed | Character |
|---|---|---|
| Supra X 125 | ~100 km/h | Lighter, more lean, 4-speed engine sound with fake gear shifts |
| PCX 160 | ~110 km/h | Smoother, CVT drone engine sound (no gear shifts), slightly heavier |

## 8. Assets

Downloading these needs web access. **Check every license before using it** and record it in `CREDITS.md`.

- **Bikes:** search Sketchfab (filter: downloadable, CC0 or CC-BY) for "Honda Supra X", "Honda PCX", "scooter low poly", "underbone motorcycle". Poly Pizza and CGTrader free are other options. If nothing is suitable, **build from primitives**:
  - Supra X: thin underbone frame, legshield, long seat, spoke wheels as cylinders
  - PCX: wide body shell (box/capsule), floorboard, big front apron
- **Rider:** Quaternius or Kenney CC0 low-poly character, recolored (dark jacket, blue jeans). Or primitives: capsule limbs plus a sphere helmet with a dark visor shell. One static riding pose, and the whole body leans with the bike.
- **Props:** Kenney (CC0), Quaternius nature packs (CC0), Poly Pizza (check per model).
- **Textures:** mostly none (vertex colors). For road markings, use a generated canvas texture.
- **Engine audio:** a CC0 loop from freesound.org (filter: CC0), or synthesize with a WebAudio oscillator, filter and noise.

## 9. Radio

- Settings panel: up to 8 stations, each with `name` + URL. Detect the type from the URL:
  - YouTube playlist (`list=`) or single video (`v=`): use the YT IFrame API `loadPlaylist({list})`, with shuffle and loop on. The player stays hidden (1×1 px or offscreen, not `display:none`, which can stop playback).
  - Spotify (`open.spotify.com/{playlist|album|track}/id`): a visible small embed iframe in a corner. The game can't control it, so a station switch only swaps the iframe.
- Default stations: a few placeholder names with empty URLs (the user adds links like K-DST or Vice City playlists). **Don't hardcode copyrighted playlist links.**
- Controls: next/previous station, plus "Radio Off". A GTA-style station name pops up at the top center for 2 seconds.
- Autoplay: browsers block it until the user interacts, so start the radio after the first key press or button press ("Press any key to ride").

## 10. Weather and time

- **Sunny:** Three.js `Sky` with the sun high, warm directional light, `scene.fog` far (~1500 m), saturated colors.
- **Foggy:** fog color ~`#cfd6d8`, near 20 m / far ~180 m, sky hidden behind the fog color, dim flat lighting. Make highland regions default to fog more often.
- Toggle manually (key/menu) or with a slow random cycle. Blend the values over about 20 seconds.
- Later: rain (particle streaks + wet road roughness), time of day (sunset).

## 11. Stops (optional mechanics)

- Prefab builders:
  - **Minimarket:** box building, glass front, colored fascia stripes, made-up name such as "TokoMart" or "SerbaMart", parking for bikes.
  - **Warung:** tarp/zinc roof, bench, gerobak (cart), plastic stools.
  - **SPBU:** red/white canopy, 2 pump islands, made-up name such as "Bensinku".
- Placement: along the roads every ~800–1500 m, more often near towns. Warungs also at viewpoints.
- Interaction: within ~6 m and below 10 km/h, show the prompt "Press E / (A) to stop". Fade to a rest screen ("Ngopi dulu..."), then continue.
- ~~Optional fuel gauge~~: dropped. The user wants no fuel at all (Crew 2 style). SPBU is a rest stop only.

## 12. Controls

| Action | Keyboard | Gamepad (standard) |
|---|---|---|
| Throttle | W / ↑ | RT (axis/button 7) |
| Brake | S / ↓ | LT (6) |
| Steer | A D / ← → | Left stick X |
| Camera orbit | Mouse drag | Right stick |
| Interact (stop) | E | A (0) |
| Switch bike | Q | Y (3) |
| Radio prev/next | [ ] | LB (4) / RB (5) |
| Weather | F | D-pad up (12) |
| Photo mode | P | Back/View (8) |
| Pause/menu | Esc | Start (9) |
| Horn (for fun, "tin tin") | H | Left stick press (10) |

Use a deadzone of ~0.15. Merge both input sources into one `actions` object every frame.

## 13. Photo mode

- Freezes the game and hides the HUD. Free camera (WASD/sticks) within ~30 m of the bike. FOV slider.
- Filters: none / warm / film grain / B&W (one post-process shader).
- Rider pose presets: riding / standing next to the bike / peace sign (simple limb rotations on the primitive rider).
- Screenshot: `renderer.domElement.toDataURL()` (needs `preserveDrawingBuffer` or rendering on demand), then download.
- Landmarks have nearby viewpoints so photos work well.

## 14. Phases (do them in order; each phase should be playable)

1. **Scaffold:** `index.html` + importmap + `serve.ps1`. A box bike on a flat plane, chase cam, keyboard + gamepad input, speedometer.
2. **MVP route:** the Central Java section. A Dieng-style foggy tea plateau, down a winding pass with retaining walls and guardrails, through rice terraces, to a south coast cliff road with warungs. Includes the road ribbon + markings, terrain flattened along the road, seeded scatter, sea plane, sunny/foggy toggle.
3. **Bikes + rider:** look for CC0/CC-BY models. Use the primitive fallback otherwise. Lean, engine sound, bike switching.
4. **Radio:** YouTube + Spotify stations, settings UI, station switching.
5. **Stops:** minimarket, warung, SPBU. Interaction + rest screen. Optional fuel.
6. **First landmarks:** Borobudur + Prambanan near the MVP route. Photo mode.
7. **Expand the map:** West Java (Puncak, Sukabumi coast, Kawah Putih), Banten (Citorek), Jakarta (Monas), East Java (Bromo). Pantura + Pansela trunk roads. Terrain chunking/streaming (load chunks within ~1.5 km).
8. **Bali + Lombok:** ferries, coastal loops, landmarks.
9. **Polish:** traffic (angkot/elf vans, trucks, other motorbikes following the splines), rain, time of day, minimap, region-name banner when entering a region ("Selamat datang di Dieng").

## 15. Performance rules

- Use `InstancedMesh` for all scatter (trees, bushes, posts, rails). Merge static geometry per chunk.
- `MeshLambertMaterial` / `MeshStandardMaterial` with `flatShading`, one shared material per color palette (vertex colors).
- Shadows: one directional light, shadow camera follows the bike, small frustum (~150 m), 2048 map.
- Target 60 fps on a laptop iGPU. Cap pixel ratio at 1.5.

## 16. Answered questions

- Fuel: none (like The Crew 2).
- Traffic: low on mountain passes, moderate in and near small towns.
- Day/night cycle: yes.
