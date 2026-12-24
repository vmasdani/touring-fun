# Touring Fun

![A rider on a sport bike passes the Puncak Pass rest stop at dusk](docs/img/touring-fun.jpg)

A free motorcycle touring game in the browser: twisty Indonesian roads in West Java, Subang and Bandung, Dieng, Jogja, Bromo, Bali and Lombok, plus three circuits. Free roam, no goals.

Play it in the browser: https://vmasdani.my.id/touring-fun

## Run

It has no build step, but it needs a web server. The page loads three.js and a font from the internet.

    powershell -ExecutionPolicy Bypass -File serve.ps1 -Port 8080

Then open http://localhost:8080/. Keyboard and gamepad both work. On a phone two sticks appear under the thumbs (left leans, right is throttle up and brake down), with small buttons for the horn and the turn signals; the game asks for landscape and offers a full-screen button. The game starts with auto steer on: the bike follows the road, holds the line the rider steered to, keeps away from the edges and slows down before bends and street ends (`jalan-desa/src/gunung/bantu.js`). A green AUTO STEER ON indicator shows it while riding; a click or tap on it turns auto steer off and the indicator red, as do B on the keyboard, the right stick button on a gamepad (R3, RS on an Xbox pad) and the start menu.

- `index.html`: Touring Fun (code in `jalan-desa/src/gunung`)
- `jalan-desa/index.html`: the first small game
- `lama.html`: the original game
- [docs/DEVELOPER_NOTES.md](docs/DEVELOPER_NOTES.md): how the city, the tunnels, the lamps and the time of day work, and what the scripts in `tools/` do

## Assets and licences

The assets in `assets/` and `jalan-desa/assets/` belong to the repository because the game cannot run without them. They were made by other people and keep their own licences: see [jalan-desa/CREDITS.md](jalan-desa/CREDITS.md) (with a link to every Sketchfab model) and [CREDITS.md](CREDITS.md). Keep both files with every copy of the game.

- The jackets and race suits use a CC BY-NC 4.0 model, so this version may not be sold or used commercially.
- ESPEBEU and MAMPIRMART are invented brands. The game is not connected to any vehicle maker or company.
