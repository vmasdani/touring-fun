# Touring Fun: rules for agents

A free motorcycle touring game in the browser (three.js, plain ES modules, no build step, no package manager). This file holds what every agent needs in every session. Details, checklists and recipes are in [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md): its chapter 0 names the sections to read for your task and the probes to run. Read those before you open the code, and not the whole guide. How the larger systems work is in [docs/DEVELOPER_NOTES.md](docs/DEVELOPER_NOTES.md).

## Where things are

- The game: `index.html` (it sets `<base href="/jalan-desa/">`) and `jalan-desa/src/gunung/*.js`, with shared modules in `jalan-desa/src/*.js`. Assets: `jalan-desa/assets/` and `assets/`.
- Not the game: `src/` and `lama.html` (the original game), `jalan-desa/index.html` and `jalan-desa/src/main.js` (the first small game). Leave them alone unless asked.
- `server/`: optional multiplayer Worker. `tools/`: development scripts. `.work/` and `downloads/`: ignored by git.
- Coordinates are metres. A distance that is shown or counted is not: a kilometre of road shows as 2.5 km (`NYATA` in `pindah.js`; circuits and the speedometer are not scaled). Show a distance through `karier.jauh()` or multiply by `NYATA`. `+z` is north, `+x` is **west**. Region definitions use `e` (east) and `n` (north) from the region centre: `x = st.cx - e`, `z = st.cz + n`.
- Code style: dense long lines, short English comments, Indonesian names in code and in the game's texts. Match it.

## Rules the user has set

- Place and road names are real Indonesian names. Only shop and fuel brands are invented: ESPEBEU and MAMPIRMART, and the part brands of the workshop (`bengkel.js`: Jukkon, Waxiw, Umah Racing, Prolinir, Kawahira, Tri-S, Jauhdriver, KuEs; a new one is checked against real makers and approved by the user). No real company names, logos or slogans.
- A bike's name in the game is never an official one: no manufacturer's name and no official model name or code, also in its `note`. Names are made up but familiar (`King 135 2tak`, `Kesatria 150`, `R-300`, `Maxi 155`), and the user approves each. Keys and file names stay as they are. `jalan-desa/CREDITS.md` keeps the titles the modellers gave their models.
- No maker's name, logo or model lettering in a model's picture either: scan the picture of every new model and paint over what is found (`tools/hapus_merek.py`, guide chapter 5), and run that tool again after every builder or converter run. Only pictures are scanned; modelled lettering is left alone.
- Only freely licensed models. Read the model's Sketchfab page, not only its licence label, and add a link to `jalan-desa/CREDITS.md`. Things without a free model are built in code with a near and a far detail level.
- No Indonesian flags and no coloured roadside banners. Gery Mang stays plain (grass, no walls, kerbs or stands). No horses at Bromo.
- Only real ferry routes. Other links between areas are tunnels.
- The road must never make the bike jump, and stays above y = 0 (the sea plane shows through below it).
- The user's laptop has integrated graphics: every effect must be cheap. Measure `frame ms` before and after.
- Never add, remove or toggle a light while the game runs; set its intensity to 0 (notes, chapter 3).
- Every menu must work with a gamepad. Menus stay compact: choose the kind first, then the variation.
- Lean comes only from the rider's input. Full riding gear is always shown. Rain and wind sounds stay subtle.
- The game must stay fully playable offline.
- Two modes: casual is the game without goals, with nothing locked and nothing to run out of, and must stay exactly that. Career adds money (rupiah), fuel and the rider's energy. Money is single-player and never goes on a leaderboard. The career can never reach a dead end: help is always there, on credit if need be. Every bike needs a price in `HARGA` (`karier.js`), approved by the user. In career mode a jump by map is travel: it costs the fuel or charge for the distance plus the fare of a ferry on the way, leaves the tank as it was, and is locked for an area the rider has never been to and for a place not found yet; in casual mode every jump stays free.
- Performance parts (the tab "Bengkel Modif", `bengkel.js`) exist in career mode only: casual always rides the stock bike. No tuned bike passes the fastest stock bike. Part prices are shares of the bike's price and stay high; the user approves them. Nothing wears except fuel and the rider's energy: no wear of tyres or parts, and no other upkeep.
- New HUD parts, panels and prompts show an icon with a bar or a number and colour states (quiet, amber, red), with at most a label or a price in words: most players are on phones. Some places carry full sentences, because the user asked for them: the career's welcome, the comparison where a bike is chosen, what the people of a job or a road event say (phone list, job card, the cards of `ucap.js` at the giver, at a thing found and as thanks at the end, and the notes at the top of the ride that say what to do next), and the phone's front page, which explains the gauges and the streak of the HUD above its tiles. A card that stops the ride is only for a moment at a person or a thing; what happens while riding gets a note that needs no press.

## Working

- Roads without a browser: `node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs [region id]`. Serve: `python tools/devserve.py --port 8101 --root .` Pictures: `python tools/banyak.py --port 8101 --sheet lembar a=@<place id> ...` (many in one browser, one sheet), or `tools/shot.py` for one picture or a probe. Look at the pictures. There are no unit tests; a change is checked in the running game.
- Search the source with `python tools/cari.py <pattern> [files]`: it prints a window round each hit. Never print or read a whole source file, `index.html` or the guide; their lines are thousands of characters long.
- Probes: `python tools/cek.py --port <port> <names>`, or `--set karier` for a whole set. While working run only the probe or the view of your change, the whole set once at the end. Start what takes more than two minutes in the background and do not wait for it with `sleep`.
- A check in a probe takes its expected value from the game's own tables, and says what it compared when it fails.
- After every edit of a source file: `node --check <file>`. A module error shows in the browser only as a load timeout.
- One headless browser at a time per agent, three at most on the machine. All temp files, downloads and test output go on drive D: (`.work/tmp`), never on C:.
- After any change to `terrain.js` or `sites.js`: compare the road samples of every area you did not mean to change with a dump from before, and check that every tunnel and harbour side road still exists (they vanish with only a console warning `no room for the road`).
- Do not regenerate `kota_data.js` or `tools/kota_utama.json` in place; see the guide.
- Commit, push and deploy only when the user asks. Releasing is done by the main session after the user's yes.
- A new bike: guide, chapter 5, "Adding a bike" (the order of work, every table entry a bike needs, what cost time before). Briefs for bike agents point there.
- Big build jobs are split over subagents in git worktrees and merged by the main session: guide, chapter 7.
- When you finish a job, add to `docs/AGENT_GUIDE.md` what you had to find out the hard way, and correct what was wrong there. Keep it short and factual.
