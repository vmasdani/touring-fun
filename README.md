# Touring Fun

![A rider on a sport bike passes the Puncak Pass rest stop at dusk](docs/img/touring-fun.jpg)

A free motorcycle touring game in the browser: twisty Indonesian roads in West Java, Subang and Bandung, Dieng, Jogja, Bromo, Bali and Lombok, plus three circuits. Free roam, no goals.

Play it in the browser: https://vmasdani.my.id/touring-fun

## Run

It has no build step, but it needs a web server. The page loads three.js and a font from the internet.

    powershell -ExecutionPolicy Bypass -File serve.ps1 -Port 8080

Then open http://localhost:8080/. Keyboard and gamepad both work.

- `index.html`: Touring Fun (code in `jalan-desa/src/gunung`)
- `jalan-desa/index.html`: the first small game
- `lama.html`: the original game
- [docs/DEVELOPER_NOTES.md](docs/DEVELOPER_NOTES.md): how the city, the tunnels, the lamps and the time of day work, and what the scripts in `tools/` do

## Assets and licences

The assets in `assets/` and `jalan-desa/assets/` belong to the repository because the game cannot run without them. They were made by other people and keep their own licences: see [jalan-desa/CREDITS.md](jalan-desa/CREDITS.md) (with a link to every Sketchfab model) and [CREDITS.md](CREDITS.md). Keep both files with every copy of the game.

- The jackets and race suits use a CC BY-NC 4.0 model, so this version may not be sold or used commercially.
- ESPEBEU and MAMPIRMART are invented brands. The game is not connected to any vehicle maker or company.

## Not in the repository

Some vehicle models used during development may not be shared, so their files are not in this repository and not on the website:

- Two traffic packs (vans, MPVs, SUVs, a sedan, trucks): their own Sketchfab pages say that they were exported from the game Bus Simulator Indonesia.
- The Hino Dutro truck: it comes from a mod of another game, and its Sketchfab Free Standard licence does not allow offering the model as a file.
- The Supra X 125: its page says that it comes from a mod of another game and that the maker is unknown.

The game runs without them. Each missing vehicle is drawn as a freely licensed stand-in (`GANTI` in `jalan-desa/src/fleet.js`; a cub, an electric scooter, cars and trucks converted with `tools/kendaraan.py`), and the Supra X is not offered as a bike. A copy that still has the files lists them in `jalan-desa/assets/models/lokal.json`, which is only read on localhost.

Still to do: freely licensed trucks, a sedan and a cub motorcycle, so that the traffic is as varied as it was.
