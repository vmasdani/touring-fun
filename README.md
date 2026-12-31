# Touring Fun

![A rider on a sport bike passes the Puncak Pass rest stop at dusk](docs/img/touring-fun.jpg)

A free motorcycle touring game in the browser: twisty Indonesian roads from Kilometer Nol in Sabang to Lombok. Free roam: nothing is locked, and a travel book keeps the places, tunnels and circuits you have found.

Play it in the browser: https://vmasdani.my.id/touring-fun

## Where you can ride

On Sumatra:

- Sabang
- Banda Aceh
- Medan
- Danau Toba
- Sumatera Barat
- Danau Maninjau
- Lampung

On Java:

- West Java
- Tangerang and Citorek
- Ciletuh and Pelabuhan Ratu
- Subang and Bandung
- Pangandaran
- Dieng
- Merbabu and Merapi
- Jogja
- Lawu and Magetan
- Pacitan
- Tulungagung and Trenggalek
- Surabaya and Madura
- Malang and Batu
- Bromo
- Baluran and Banyuwangi

On Bali and Lombok:

- Bali
- East Bali
- Lombok

Plus three circuits.

## Run

It has no build step, but it needs a web server. The page loads three.js and a font from the internet.

1. Start the server in the folder of the repository:

       powershell -ExecutionPolicy Bypass -File serve.ps1 -Port 8080

2. Open http://localhost:8080/.
3. Ride: see Controls below.

## Controls

- **Keyboard and gamepad:** both work.
- **Phone:** two sticks appear under the thumbs (left leans, right is throttle up and brake down), with small buttons for the horn and the turn signals. The game asks for landscape and offers a full-screen button.
- **Auto steer:** the game starts with it on. The bike follows the road, holds the line the rider steered to, keeps away from the edges and slows down before bends and street ends (`jalan-desa/src/gunung/bantu.js`).
  - A green AUTO STEER ON indicator shows it while riding.
  - To turn it off (the indicator turns grey): click or tap the indicator, press B on the keyboard, press the right stick button on a gamepad (R3, RS on an Xbox pad), or use the start menu.
- **Getting off the bike:** with the bike standing still, press T (the left stick button on a gamepad, a tap on the prompt on a phone).
  - The rider walks and the bike stays where it was parked.
  - Photo mode starts as a selfie.
  - The same button near the bike gets on again.

## Offline and online

The game starts offline, and everything works that way.

- **Seeing who plays:** when the server can be reached, the start menu and the riding screen show how many people are playing.
- **Going online:** the menu (row Mode) and the map have a switch to online.
  - The other riders are on the road as ghosts: you see them, also as light blue dots on the maps, but cannot collide with them.
  - Before going online you pick a rider name, or take a random one. It is shown above your bike and beside your dot.
  - The riding screen says how many riders are in your area.
  - There is no chat.
- **Going offline:** there is no limit of riders or of time. You go offline when you choose to, when you stop riding for a minute or when the connection is lost.
- **Leaderboard ("Peringkat"):** in the menu and on the map. It lists the kilometres ridden today and this week, with the bike ridden longest, for every player who has a rider name, online or not. The game asks for a name before the first ride, and it can be skipped.
- **When the server is away:** the server is a Cloudflare Worker with daily limits, set to whatever the Cloudflare plan of the account that runs it allows (`server/cloudflare.config.ts`). When it is missing or has used up its limits for the day, Online cannot be selected and the menu says why.
- **A local copy** has no server. The one in `server/` can be run locally, see [server/README.md](server/README.md).
- **LAN:** playing together over a local network is not supported yet.

## What is in the repository

- `index.html`: Touring Fun (code in `jalan-desa/src/gunung`)
- `jalan-desa/index.html`: the first small game
- `lama.html`: the original game
- `server/`: the optional multiplayer server, a Cloudflare Worker
- [docs/DEVELOPER_NOTES.md](docs/DEVELOPER_NOTES.md): how the city, the tunnels, the lamps and the time of day work, and what the scripts in `tools/` do

## Assets and licences

The assets in `assets/` and `jalan-desa/assets/` belong to the repository because the game cannot run without them. They were made by other people and keep their own licences: see [jalan-desa/CREDITS.md](jalan-desa/CREDITS.md) (with a link to every Sketchfab model) and [CREDITS.md](CREDITS.md). Keep both files with every copy of the game.

- The jackets and race suits use a CC BY-NC 4.0 model, so this version may not be sold or used commercially.
- ESPEBEU and MAMPIRMART are invented brands. The game is not connected to any vehicle maker or company.
