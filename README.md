# Touring Fun

![A rider on a sport bike passes the Puncak Pass rest stop at dusk](docs/img/touring-fun.jpg)

A free motorcycle touring game in the browser: twisty Indonesian roads from Kilometer Nol in Sabang to Lombok. On Sumatra: Sabang, Banda Aceh, Danau Toba, Sumatera Barat, Danau Maninjau and Lampung. On Java, Bali and Lombok: West Java, Tangerang and Citorek, Ciletuh and Pelabuhan Ratu, Subang and Bandung, Pangandaran, Dieng, Merbabu and Merapi, Jogja, Lawu, Pacitan, Tulungagung and Trenggalek, Surabaya and Madura, Malang and Batu, Bromo, Baluran and Banyuwangi, Bali, East Bali and Lombok. Plus three circuits. Free roam: nothing is locked, and a travel book keeps the places, tunnels and circuits you have found.

Play it in the browser: https://vmasdani.my.id/touring-fun

## Run

It has no build step, but it needs a web server. The page loads three.js and a font from the internet.

    powershell -ExecutionPolicy Bypass -File serve.ps1 -Port 8080

Then open http://localhost:8080/. Keyboard and gamepad both work. On a phone two sticks appear under the thumbs (left leans, right is throttle up and brake down), with small buttons for the horn and the turn signals; the game asks for landscape and offers a full-screen button. The game starts with auto steer on: the bike follows the road, holds the line the rider steered to, keeps away from the edges and slows down before bends and street ends (`jalan-desa/src/gunung/bantu.js`). A green AUTO STEER ON indicator shows it while riding; a click or tap on it turns auto steer off and the indicator grey, as do B on the keyboard, the right stick button on a gamepad (R3, RS on an Xbox pad) and the start menu. With the bike standing still, T (the left stick button on a gamepad, a tap on the prompt on a phone) gets off the bike: the rider walks, the bike stays where it was parked, photo mode starts as a selfie, and the same button near the bike gets on again.

The game starts offline, and everything works that way. When its server can be reached, the start menu and the riding screen show how many people are playing, and the menu (row Mode) and the map have a switch to online. Online, the other riders are on the road as ghosts: you see them, also as light blue dots on the maps, but cannot collide with them. Before going online you pick a rider name (or take a random one); it is shown above your bike and beside your dot, and the riding screen says how many riders are in your area. There is no chat. The menu and the map also have "Peringkat": today's leaderboard of kilometres ridden, for every player who has a rider name, online or not (the game asks for a name before the first ride and it can be skipped). There is no limit of riders or of time; you go offline when you choose to, when you stop riding for a minute or when the connection is lost. The server has a daily quota that keeps it inside a free plan. When the server is missing or out of its daily quota, Online cannot be selected and the menu says why. A local copy has no server; the one in `server/` can be run locally, see [server/README.md](server/README.md).

- `index.html`: Touring Fun (code in `jalan-desa/src/gunung`)
- `jalan-desa/index.html`: the first small game
- `lama.html`: the original game
- `server/`: the optional multiplayer server, a Cloudflare Worker
- [docs/DEVELOPER_NOTES.md](docs/DEVELOPER_NOTES.md): how the city, the tunnels, the lamps and the time of day work, and what the scripts in `tools/` do

## Assets and licences

The assets in `assets/` and `jalan-desa/assets/` belong to the repository because the game cannot run without them. They were made by other people and keep their own licences: see [jalan-desa/CREDITS.md](jalan-desa/CREDITS.md) (with a link to every Sketchfab model) and [CREDITS.md](CREDITS.md). Keep both files with every copy of the game.

- The jackets and race suits use a CC BY-NC 4.0 model, so this version may not be sold or used commercially.
- ESPEBEU and MAMPIRMART are invented brands. The game is not connected to any vehicle maker or company.
