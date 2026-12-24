# Touring Fun multiplayer server

A Cloudflare Worker with one Durable Object (`worker.js`). The game works without it: a copy of the game that cannot reach a server simply stays offline.

What it does:

- Every open game page holds one WebSocket to it. The server tells all pages how many players there are, also the offline ones.
- A rider who switches to online is shown to the other online riders as a ghost: riders see each other but never collide. There are no names and no chat.

## Limits (Workers Free plan)

The free plan allows 100,000 Durable Object requests and 13,000 GB-s a day. Twenty incoming WebSocket messages count as one request; outgoing messages are free. The limits in `cloudflare.config.ts` keep the server inside the plan:

| Setting | Default | Meaning |
| --- | --- | --- |
| `MAX_ONLINE` | 12 | riders online at the same time |
| `SESSION_MIN` | 30 | minutes of one online session |
| `DAY_MESSAGES` | 1,500,000 | incoming messages a day (75,000 requests); after that online mode is closed until 00:00 UTC |
| `MAX_SOCKETS` | 300 | open game pages |
| `IDLE_SEC` | 90 | an online rider who sends nothing for this long is put offline when another page comes, goes or asks for a place |
| `ORIGINS` | the game's site | pages that may connect |

One object serves everybody, so even awake all day it uses 11,059 GB-s. It has no timers: it sleeps when no online rider is sending. The game adds its own limit of 30 online minutes a day for each player.

## Run and test locally

    npm install
    npm run dev          # ws://localhost:8787/touring-fun-mp/ws, pages on localhost may connect

Open the game with `?mp=ws://localhost:8787/touring-fun-mp/ws` to use it. To run the test, start a fresh server with small limits and run `node test.mjs` (see the first lines of `test.mjs`).

## Deploy

    npm run deploy       # cf deploy, with the login of the Cloudflare CLI (cf auth login)

`cloudflare.config.ts` puts the server on the route `vmasdani.my.id/touring-fun-mp/*`, on the same host as the game, which looks for it at `wss://<host>/touring-fun-mp/ws`. For another site, change the route and `ORIGINS`.

## Messages

The page connects to `/touring-fun-mp/ws?v=1`. Text messages are JSON, except `ping`.

From the server:

| Message | Meaning |
| --- | --- |
| `{"t":"n","n":12,"on":3,"max":12,"open":true}` | 12 pages open, 3 riders online, at most 12 online; `open` is false when the day's messages are used up. Sent after connecting and whenever a number changes. |
| `{"t":"ok","id":2,"ms":1800000,"all":[[1,{"b":"r3"}]]}` | you are online with id 2 for at most `ms` milliseconds; `all` lists the riders already online as `[id, look]`. Their last positions follow as frames. |
| `{"t":"no","why":"full"}` | not online: `full`, `quota` (day used up) or `ver` (old game version) |
| `{"t":"in","id":3,"look":{...}}` | a rider came online, or changed their look |
| `{"t":"out","id":3}` | a rider went offline |
| `{"t":"end","why":"time"}` | you are offline again: `time` (session over), `quota`, `idle` (silent for 90 s) or `rate` |
| `pong` | answer to `ping` |
| binary | a position frame of another rider: one byte with the rider's id, then the frame as that rider sent it |

From the page:

| Message | Meaning |
| --- | --- |
| `ping` | keep-alive; answered without waking the object |
| `{"t":"on","look":{...}}` | go online, or change the look while online. `look` holds up to 8 short values (keys of 1 to 8 lower-case letters; values of 1 to 24 letters, digits, `_`, `.` or `-`); anything else is dropped. |
| `{"t":"off"}` | go offline |
| binary, 4 to 48 bytes | a position frame, at most 12 a second. The server does not read it. |

The position frame is the game's own business (`jalan-desa/src/gunung/net.js`). It is little-endian:

| Bytes | Type | Value |
| --- | --- | --- |
| 0 | f32 | x |
| 4 | f32 | y |
| 8 | f32 | z |
| 12 | i16 | heading, rad x 10000 |
| 14 | i16 | lean, rad x 10000 |
| 16 | i16 | speed, m/s x 100 |
| 18 | u8 | flags: 1 left signal, 2 right signal, 4 brake, 8 foot down |
| 19 | u8 | the sender's clock in steps of 8 ms, modulo 256; lets the others even out irregular delivery |
