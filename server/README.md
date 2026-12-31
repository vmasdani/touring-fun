# Touring Fun multiplayer server

A Cloudflare Worker with one Durable Object (`worker.js`). The game works without it: a copy of the game that cannot reach a server simply stays offline.

What it does:

- Every open game page holds one WebSocket to it. The server tells all pages how many players there are, also the offline ones.
- A rider who switches to online is shown to the other online riders as a ghost: riders see each other but never collide. Each rider has a name, chosen in the game before going online; it travels in the look under the key `n` (spaces as `_`) and the game shows it above the bike and on the map. There is no chat.
- It keeps visit statistics, which only the owner can see on a page of their own (chapter *Statistics*).
- It tells every game page the leaderboard of the day and of the week: the kilometres ridden by the players who gave themselves a name, online or not.

## Limits (Workers Paid plan)

The server ran on the Workers Free plan until 2026-12-30 and now runs on Workers Paid (5 dollars a month), because a day of players no longer fitted into the free plan. The paid plan includes 1 million Durable Object requests and 400,000 GB-s a month, and has no daily limit: more requests cost 0.15 dollars a million. Twenty incoming WebSocket messages count as one request; outgoing messages are free. The limits in `cloudflare.config.ts` bound what a day can cost:

| Setting | Default | Meaning |
| --- | --- | --- |
| `DAY_MESSAGES` | 20,000,000 | incoming messages a day (1 million requests, 0.15 dollars); after that online mode is closed until 00:00 UTC |
| `MAX_SOCKETS` | 2,000 | open game pages |
| `IDLE_SEC` | 90 | an online rider who sends no position for this long is put offline |
| `STALE_SEC` | 300 | a page that sent no ping for this long is closed (the game pings every 100 s and connects again by itself) |
| `SWEEP_SEC` | 120 | how often the alarm looks for such riders and pages, while somebody is online |
| `ORIGINS` | the game's site | pages that may connect |
| `STATS_VISITS` | 50,000 | new visits recorded a day; later ones can play as usual and are not counted |
| `STATS_WRITES` | 2,000,000 | rows the statistics write a day; after that `st` messages are dropped until 00:00 UTC |
| `STATS_READS` | 1,000,000,000 | rows the statistics page and the leaderboard may read a day |

One object serves everybody, so even awake all day it uses 11,059 GB-s, about 343,000 in a month of 31 days: inside what the plan includes. It sleeps when no online rider is sending.

To go back to the free plan (100,000 requests, 100,000 rows written and 5 million rows read a day), use the defaults in the code: `DAY_MESSAGES` 1,500,000, `MAX_SOCKETS` 300, `STATS_VISITS` 1,000, `STATS_WRITES` 30,000, `STATS_READS` 1,500,000. On 2026-12-30 those were too small by midday: 1,000 visits were recorded before 11:00 WIB.

There is no limit of riders and no limit of time. A rider is online until the game says `off` (the player's choice, or one minute without riding), until the connection closes, or until the rider has sent nothing for `IDLE_SEC`. A closed connection is noticed at once. Silence is found by a Durable Object alarm, which is set when a rider goes online and set again every `SWEEP_SEC` as long as somebody is online; after the last rider it runs once more and then stops, so it never keeps the object awake. The same check runs whenever a page connects or closes. What still bounds a day is `DAY_MESSAGES`: a riding rider sends 5 positions a second, so the budget is about 1,080 hours of riding a day, shared by everybody. One technical ceiling remains: 250 riders at once, because the rider id in front of a position frame is one byte.

## Run and test locally

    npm install
    npm run dev          # ws://localhost:8787/touring-fun-mp/ws, pages on localhost may connect

Open the game with `?mp=ws://localhost:8787/touring-fun-mp/ws` to use it. To run the test, start a fresh server with small limits and run `node test.mjs` (see the first lines of `test.mjs`). `stats_test.mjs` does the same for the statistics.

## Deploy

    npm run deploy       # cf deploy, with the login of the Cloudflare CLI (cf auth login)

`cloudflare.config.ts` puts the server on the route `vmasdani.my.id/touring-fun-mp/*`, on the same host as the game, which looks for it at `wss://<host>/touring-fun-mp/ws`. For another site, change the route and `ORIGINS`.

## Statistics

The code is in `stats.js` (storage, login, rate limits) and `stats_page.js` (the page). They use the object's own SQLite storage, no other database.

| Route | Answer |
| --- | --- |
| `GET /touring-fun/stats` | the login form, or the dashboard with a valid session |
| `POST /touring-fun/stats/login` | form field `key`; sets the session cookie (30 days) |
| `POST /touring-fun/stats/logout` | clears the cookie |
| `GET /touring-fun/stats/api` | the numbers as JSON; 401 without a session. `last` holds the newest 3,000 visits, each as a list (the order is in `stats.js`); the page sorts, filters and pages them itself, so that costs the server nothing. `top` and `topw` are the leaderboards of the day and of the week (name, metres, bike), `live` the two days that were counted from the visits themselves, `summed` the newest day that has its daily summary |

The key is the Worker secret `STATS_KEY`. Without it all these routes answer 404. Use a long random one, for example from `node -e "console.log(crypto.randomUUID())"`. Either upload it with a deploy, from a JSON file outside the repository that holds `{"STATS_KEY":"..."}`:

    npx cf deploy --secrets-file <file>

or set it on the server that is already there (the value then stays in the history of the shell):

    npx cf workers secrets update STATS_KEY --worker touring-fun-mp --type secret_text --text <key>

Later deploys keep it. A new key ends all sessions. For a local server put `STATS_KEY=<any key>` in `server/.dev.vars` (ignored by git).

The session is checked in the Worker, so a stranger never reaches the Durable Object. Rate limits: 5 logins in 10 minutes and 60 requests a minute for the page and the API, per client (an IPv6 /64 counts as one client), then 429 with `Retry-After`. The counters are in the Cache API under a keyed hash of the address, so they count per Cloudflare data centre and can let a few more through when requests arrive at the same moment. They do not replace a long key.

### Daily summaries

The page never reads the visits of 90 days. Three tables hold what it needs:

| Table | One row per | Used for |
| --- | --- | --- |
| `kunjung` | visit | today and yesterday, the leaderboard, the table of the newest 3,000 visits |
| `harian` | finished day | every older day: visits, players, time, distance, online visits, and what the charts show of it (hours, countries, devices, languages, bikes, areas; the largest 300 of each) |
| `orang` | player | first and last day; the different players of the last 7, 30 or 90 days are those whose last day lies in them |

A day is finished two days later, because a page that stays open over midnight still writes into the visit of the day before; what such a page writes after that is not counted. The summary is made when a game or the statistics page is next used on a new UTC day (07:00 WIB). So a load of the page reads the visits of two days, at most 90 rows of `harian`, and counts the rows of `orang`; before 2026-12-31 it read every visit of 90 days into memory. On the page, a mark at each heading says where its numbers come from: **Live** (counted from the visits themselves, at most a minute old) or **Daily summary** (finished days from `harian`, with today and yesterday added live, so those numbers are up to date as well).

What it costs of the plan (50 million rows written and 25 billion rows read a month are included): a new visit writes 2 rows, one more when it is the player's first of the day, and an `st` message writes 2, so a page that is ridden for an hour writes about 43. `STATS_WRITES` and `STATS_READS` are each about 1.2 times a thirtieth of that, so a busy day has room and an ordinary month stays inside the plan. Only a month in which every day reaches the limit costs extra: at most 10 million rows written (1 dollar a million) and 5 billion rows read (0.001 dollars a million). On 2026-12-31 a day used about 120,000 rows written and 3.5 million rows read. `STATS_VISITS` has no limit of the plan behind it: a visit wrote about 7 rows that day, so 50,000 visits fit into `STATS_WRITES` several times. `DAY_MESSAGES` does not follow this rule: a thirtieth of the included million requests is 667,000 messages, less than a morning of players, so it bounds the price of a day instead. The leaderboard reads today's visits at most once a minute, out of the same budget of rows read as the statistics page. When the budget is used up, online mode goes on as usual.

To see the page with sample data, run a local server with an empty database and fill it:

    npx cf dev -- --port 8787 --var DEV:1 --var STATS_VISITS:5000 --var STATS_WRITES:100000 --persist-to <an empty folder>
    node ../tools/stats_contoh.mjs http://localhost:8787

### What is collected

One row for each visit (each time the game is loaded): the first and the last time, country and city as Cloudflare reports them, device class (phone, tablet, computer), browser family, language, a random visitor id that the game keeps in the browser's local storage, the online name if one was set, area and bike with the time ridden in each, time and distance ridden, the number of places found, the hours of the day in which the page was active, and whether the player went online. IP addresses and the User-Agent text are not stored, and the game sets no cookies; only the owner's statistics page has one, for its login. All of this is seen by the owner only, with one exception: the name a player chose, the distance that player rode today and this week, and the bike ridden longest in that time are shown to every player, on the leaderboard. After 90 days the visits of a day are cleared away; its daily summary and the row of each player (a random id with the first and the last day) stay. This clearing happens when a game or the statistics page is next used on a new day, three days' worth at a time.

## Messages

The page connects to `/touring-fun-mp/ws?v=1`. Text messages are JSON, except `ping`.

From the server:

| Message | Meaning |
| --- | --- |
| `{"t":"n","n":12,"on":3,"max":250,"open":true,"at":{"puncak":2,"banten":1}}` | 12 pages open, 3 riders online; `max` is only there for game pages from before the limit of riders was removed; `open` is false when the day's messages are used up; `at` counts the online riders by the value `a` of their look, which the game sets to the area they ride in. Sent after connecting and whenever a number changes. |
| `{"t":"ok","id":2,"now":1798761600000,"ms":86400000,"all":[[1,{"b":"r3"}]]}` | you are online with id 2; `now` is the server's time (ms since 1970, UTC): the game sets its shared clock by it, from which every device works out the same time of day and weather (a page that does not know it ignores it, and without it the game uses the device's clock); `ms` is a day, for older game pages that end their session after that time; `all` lists the riders already online as `[id, look]`. Their last positions follow as frames. |
| `{"t":"no","why":"full"}` | not online: `quota` (day used up), `ver` (old game version) or `full` (250 riders) |
| `{"t":"in","id":3,"look":{...}}` | a rider came online, or changed their look |
| `{"t":"out","id":3}` | a rider went offline |
| `{"t":"end","why":"time"}` | you are offline again: `quota`, `idle` (silent for 90 s) or `rate` |
| `{"t":"top","top":[["Budi",52300,"rxk"],["Sari",18040,"cub"]],"n":14,"me":[9,4100],"w":{"top":[...],"n":40,"me":[12,9300]}}` | answer to `top`: today's leaderboard (the day is counted in WIB), and under `w` the same three values for the week, from Monday up to today. `top`: the first 10 players as name, metres and the key of the bike ridden longest in that day or week (empty when none is known; game pages from before it read only the first two), the longest first; `n`: how many players are on it; `me`: place and metres of the player who asked, or null. Only players with a name and some distance are on it; a player's visits of the day add up. The list is at most a minute old. |
| `pong` | answer to `ping` |
| binary | a position frame of another rider: one byte with the rider's id, then the frame as that rider sent it |

From the page:

| Message | Meaning |
| --- | --- |
| `ping` | keep-alive; answered without waking the object |
| `{"t":"on","look":{...}}` | go online, or change the look while online. `look` holds up to 8 short values (keys of 1 to 8 lower-case letters; values of 1 to 24 letters, digits, `_`, `.` or `-`); anything else is dropped. |
| `{"t":"off"}` | go offline |
| `{"t":"top"}` | ask for today's and the week's leaderboard; any page may, online or not, after its `hi` |
| `{"t":"hi","v":"5ac1...","s":"9eed...","l":"id","m":1}` | statistics, once after connecting: visitor id and visit id (12 to 40 lower-case letters or digits; a reconnect sends the same ones), language, 1 for a touch screen |
| `{"t":"st","a":"bromo","b":"r3","m":5200,"s":410,"f":7,"n":"Budi","o":0}` | statistics: area, bike, metres and seconds ridden in this visit, places found, the name the player chose or `""`, 1 while online. Every 180 s while the page is visible and something changed, and when the page is hidden or left. The server takes one in 20 s and drops the others silently. |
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
