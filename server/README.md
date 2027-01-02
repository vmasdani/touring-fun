# Touring Fun multiplayer server

A Cloudflare Worker with one Durable Object (`worker.js`). The game works without it: a copy of the game that cannot reach a server simply stays offline.

What it does:

- Every open game page holds one WebSocket to it. The server tells all pages how many players there are, also the offline ones.
- A rider who switches to online is shown to the other online riders as a ghost: riders see each other but never collide. Each rider has a name, chosen in the game before going online; it travels in the look under the key `n` (spaces as `_`) and the game shows it above the bike and on the map. There is no chat.
- It keeps visit statistics, which only the owner can see on a page of their own (chapter *Statistics*).
- It tells every game page the leaderboard of the day and of the week: the kilometres ridden by the players who gave themselves a name, online or not.
- It keeps player accounts (a name and a password) and one cloud save for each (chapter *Accounts and saves*). This part needs a D1 database; without one it is switched off and the rest works.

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

Open the game with `?mp=ws://localhost:8787/touring-fun-mp/ws` to use it. To run the test, start a fresh server with small limits and run `node test.mjs` (see the first lines of `test.mjs`). `stats_test.mjs` does the same for the statistics, `akun_test.mjs` for the accounts.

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
| `GET /touring-fun/stats/api` | the numbers as JSON; 401 without a session. `last` holds the newest 3,000 visits, each as a list (the order is in `stats.js`); the page sorts, filters and pages them itself, so that costs the server nothing. `top` and `topw` are the leaderboards of the day and of the week (name, metres, bike), `live` the two days that were counted from the visits themselves, `summed` the newest day that has its daily summary, `career` and `accounts` the section *Karier* (*The career*) |

The key is the Worker secret `STATS_KEY`. Without it all these routes answer 404. Use a long random one, for example from `node -e "console.log(crypto.randomUUID())"`. Either upload it with a deploy, from a JSON file outside the repository that holds `{"STATS_KEY":"..."}`:

    npx cf deploy --secrets-file <file>

or set it on the server that is already there (the value then stays in the history of the shell):

    npx cf workers secrets update STATS_KEY --worker touring-fun-mp --type secret_text --text <key>

Later deploys keep it. A new key ends all sessions. For a local server put `STATS_KEY=<any key>` in `server/.dev.vars` (ignored by git).

The session is checked in the Worker, so a stranger never reaches the Durable Object. Rate limits: 5 logins in 10 minutes and 60 requests a minute for the page and the API, per client (an IPv6 /64 counts as one client), then 429 with `Retry-After`. The counters are in the Cache API under a keyed hash of the address, so they count per Cloudflare data centre and can let a few more through when requests arrive at the same moment. They do not replace a long key.

### Daily summaries

The page never reads the visits of 90 days. Three tables hold what it needs (a fourth, `nama`, has one row for each name and player with the last day, and is only read at a sign-up, see *Accounts and saves*):

| Table | One row per | Used for |
| --- | --- | --- |
| `kunjung` | visit | today and yesterday, the leaderboard, the table of the newest 3,000 visits |
| `harian` | finished day | every older day: visits, players, time, distance, online visits, and what the charts show of it (hours, countries, devices, languages, bikes, areas; the largest 300 of each), and its career numbers (`k` in the column `x`) |
| `orang` | player | first and last day; the different players of the last 7, 30 or 90 days are those whose last day lies in them |

A day is finished two days later, because a page that stays open over midnight still writes into the visit of the day before; what such a page writes after that is not counted. The summary is made when a game or the statistics page is next used on a new UTC day (07:00 WIB). So a load of the page reads the visits of two days, at most 90 rows of `harian`, and counts the rows of `orang`; before 2026-12-31 it read every visit of 90 days into memory. On the page, a mark at each heading says where its numbers come from: **Live** (counted from the visits themselves, at most a minute old) or **Daily summary** (finished days from `harian`, with today and yesterday added live, so those numbers are up to date as well).

What it costs of the plan (50 million rows written and 25 billion rows read a month are included): a new visit writes 2 rows, one more when it is the player's first of the day, and an `st` message writes 2, with or without the career's numbers, so a page that is ridden for an hour writes about 43. `STATS_WRITES` and `STATS_READS` are each about 1.2 times a thirtieth of that, so a busy day has room and an ordinary month stays inside the plan. Only a month in which every day reaches the limit costs extra: at most 10 million rows written (1 dollar a million) and 5 billion rows read (0.001 dollars a million). On 2026-12-31 a day used about 120,000 rows written and 3.5 million rows read. `STATS_VISITS` has no limit of the plan behind it: a visit wrote about 7 rows that day, so 50,000 visits fit into `STATS_WRITES` several times. `DAY_MESSAGES` does not follow this rule: a thirtieth of the included million requests is 667,000 messages, less than a morning of players, so it bounds the price of a day instead. The leaderboard reads today's visits at most once a minute, out of the same budget of rows read as the statistics page. When the budget is used up, online mode goes on as usual.

To see the page with sample data, run a local server with an empty database and fill it:

    npx cf dev -- --port 8787 --var DEV:1 --var STATS_VISITS:5000 --var STATS_WRITES:100000 --persist-to <an empty folder>
    node ../tools/stats_contoh.mjs http://localhost:8787

### The career

The section *Karier* of the page. Money is single-player and can be edited by anybody, so nothing of it is trusted: the time is held against the server's clock, the distributions count every player once, and a visit that claims more money than riding can make stays out of the sums and is counted as left out.

The numbers come in the message `st` (fields `ks`, `kb`, `kt`, `kp`, see *Messages*) and are kept in two columns of `kunjung`, in the same row that the message writes anyway:

| Column | Value |
| --- | --- |
| `ks` | seconds ridden in the career, never more than the seconds ridden; NULL for a visit whose page does not tell (from before the career's numbers), which is then not in the share either |
| `kar` | `''`, or JSON `{ b: { reason: [bookings, rupiah] }, r: [tows, pushes, faints], p: [balance step, bikes owned, parts] }` |

A table from before gets the two columns when the object starts (`ALTER TABLE ... ADD COLUMN`, no row is rewritten); nothing has to be applied by hand. In `harian` a finished day keeps them in `x` under `k`: `v` visits with a career, `s` seconds in it, `t` seconds of all visits that tell, `p` players, `L` visits over the bound, and of the others `j` career seconds, `r` rescues and `b` `[reason, bookings, rupiah]`, at most 60. A day without `k` is from before.

A visit is over the bound when its income is above Rp 5 million plus Rp 40 million for each hour ridden. Two things are not income of riding and have Rp 100 million on top of that: what was taken for sold bikes (`jual`), and all that was spent, because a dear bike is paid with what was saved before, while an edited balance buys the whole shop. Its time stays in the share and its player in the count of players.

Balance, bikes and parts come from the newest visit of every player in the last 7 days. The five finished ones of these days are read once a day for as long as the object stays awake, and count as rows read.

The accounts come from D1 in three statements, kept for a minute: accounts, those used in the last 7 and 30 days (a session's use is written at most once a day), flagged ones, new ones per day (UTC, deleted ones included), and the median net worth of the saves with a career whose account has no flag. They read every row of `akun` and of the saves, more than once. Without the binding, or when D1 does not answer, `accounts` is null and the page says so.

### What is collected

One row for each visit (each time the game is loaded): the first and the last time, country and city as Cloudflare reports them, device class (phone, tablet, computer), browser family, language, a random visitor id that the game keeps in the browser's local storage, the online name if one was set, area and bike with the time ridden in each, time and distance ridden, the number of places found, the hours of the day in which the page was active, and whether the player went online. Of the career, if it was played in the visit: the time ridden in it, how often and how much money came in or went out for each reason (jobs, petrol, bikes and so on), how often the rider was towed, pushed or passed out, in which of seven steps the balance lies (not the balance itself), the number of bikes owned, and the levels of the parts on the bike in use. Without the career only its time is sent, which is zero. IP addresses and the User-Agent text are not stored, and the game sets no cookies; only the owner's statistics page has one, for its login. For 90 days it also keeps which visitor id rode under which name (the last day of each). All of this is seen by the owner only, with one exception: the name a player chose, the distance that player rode today and this week, and the bike ridden longest in that time are shown to every player, on the leaderboard. After 90 days the visits of a day are cleared away; its daily summary and the row of each player (a random id with the first and the last day) stay. This clearing happens when a game or the statistics page is next used on a new day, three days' worth at a time.

A player who makes an account gives a name and a password; nobody has to. The account stores: the name; the password and the recovery code as salted hashes, never as they are; the day and time it was made and of the last use (written at most once a day); the random visitor ids of up to 20 devices that logged in, which connect the account to the visits above; the sessions (a hash of each token, with its times); the newest save as the game sent it, with the net worth and the kilometres in it; and whether the net worth once grew faster than riding allows, with a count. Older saves are overwritten; the D1 database itself can be put back to any minute of the last 30 days, so that is how long overwritten and deleted data can still be recovered by the owner. There is no email address, so there is no way back into an account for a player who has lost both the password and the recovery code. A player can delete the account in the game, and its saves, sessions and devices go with it. The IP address is used for the limits only as a keyed hash in a cache that lives for at most an hour. The game still sets no cookies.

## Accounts and saves

The code is in `akun.js`, the tables are in `migrations/`, and the game's side is `jalan-desa/src/gunung/akun.js`. The game stays fully playable without it: local storage is the truth and the save here is a copy that follows it. Money is single-player and never goes on a leaderboard. The routes run in the Worker and do not wake the Durable Object, with one exception at a sign-up (*Names*).

All routes are under `/touring-fun-mp/akun/`, with JSON in and out. Those marked * need the header `Authorization: Bearer <token>`.

| Route | Sends | Answer |
| --- | --- | --- |
| `POST daftar` | `{ nama, sandi, vid }` | makes an account: `{ token, nama, kode }`; `kode` is the recovery code, shown only now. `vid` is the visitor id of the statistics, or nothing |
| `POST masuk` | `{ nama, sandi, vid }` | `{ token, nama }` |
| `POST keluar` * | | `{}`; this session ends |
| `GET saya` * | | `{ nama, dibuat }`: the name and the day the account was made (UTC) |
| `GET nama?n=...` | | `{ bebas }`: true when no account has the name |
| `GET simpan` * | | `{ rev, data, t }`, the newest save and its time (ms); `{ rev: 0, data: null, t: 0 }` when there is none |
| `PUT simpan` * | `{ rev, data, harta, km }` | `{ rev }`, the new revision. `rev` in the request is the revision this save was made from, 0 for the first. `data` is text of at most 32 kB (32,768 bytes in UTF-8) that the server does not read; `harta` (rupiah, money and bikes) and `km` are numbers; `harta` is stored up to 100 billion either way, a larger one as that. When `rev` is not the stored one nothing is stored, and the answer is 409 with the stored `{ e: "konflik", rev, data, t }` |
| `POST ajak` | `{ nama, vid }` | a newcomer opened the link of the account `nama`: `{ baru: true, nama }` with the name as the account writes it, or `{ baru: false }` (*Inviting friends*) |
| `POST ajakjadi` | `{ vid }` | `{}`; that newcomer has finished a first job |
| `POST sandi` * | `{ lama, baru }` | `{}`; the password is changed and the other sessions end |
| `POST pulih` | `{ nama, kode, baru }` | `{ kode }`, a new recovery code; all sessions end, so the player logs in again. Capital letters, spaces and dashes in the code do not matter |
| `POST hapus` * | `{ sandi }` | `{}`; the account is deleted with its save, sessions and devices |

An error is a code in `e`, never a sentence:

| `e` | Status | Meaning |
| --- | --- | --- |
| `nama` | 400 | not a name an account can have |
| `sandi` | 400 | the (new) password does not have 8 to 72 characters |
| `isi` | 400 | not a JSON object, or a save with wrong fields |
| `salah` | 401 | name, password or recovery code is not right (which of them is not said) |
| `sesi` | 401 | no token, or a session that has ended |
| `asal` | 403 | the page is not in `ORIGINS` |
| `tiada` | 404 | this server has no account database |
| `rute`, `cara` | 404, 405 | no such route; not with this method |
| `dipakai` | 409 | the name is taken |
| `konflik` | 409 | the save on the server is from another revision; it comes with the answer |
| `besar` | 413 | the body or the save is too large |
| `tunggu` | 429 | too many requests; `detik` and `Retry-After` say how long to wait |
| `penuh` | 503 | no more new accounts today (until 00:00 UTC) |
| `server` | 503 | the database did not answer |
| `luring` | | made by the game's module, not by the server: no server, no network, or no answer |

### Inviting friends

An account's link is `https://vmasdani.my.id/touring-fun/?ajak=<name>` (spaces as `_`). The newcomer gets Rp 100.000, the inviter Rp 250.000 after the newcomer's first job. The server never books money: it keeps who invited whom (`ajakan`) and tells the inviter's game which rewards wait. The amounts and the cap are `AJAK` in `akun.js`; the two amounts are also `AJAK` in the game's `simpanan.js`, which books them.

- **Who is new**: a visitor id that was never written down before and is on no account older than the invitation. That rules out every device of the inviter. The game itself only asks on a device without a career, a travel book or a login. Somebody who clears the browser's storage is a new visitor; the cap bounds what that brings.
- **The cap**: three rewards a day (WIB) for one inviter. Further ones get the next day with room, none is dropped.
- **Delivery**: `GET simpan` also answers `ajak: { h, jadi, tunggu }` (`h`: ids of at most 12 rewards that wait; friends with a job done; friends without one) and `PUT simpan` answers `ajak: { h }`. The game books a reward and keeps its id in the career in one write, and sends the ids of its career as `ajak` with every save. A reward is struck off only when a save that holds its id has been stored.
- The worth check below leaves room for the bonus and for the rewards struck off with that save.

### Names

The characters are those of the online names (letters and digits of any script, space, `_`, `.`, `-`), 3 to 16 of them. Two names are the same when they fold to the same text (`lipatNama` in `stats.js`): Unicode NFKC (so full-width letters are the ordinary ones), every run of spaces and `_` becomes one space, spaces at the ends go away, then upper case, lower case and NFKC again (so `ß` is `ss`). Accents count, and so do dots and dashes. Look-alikes of other scripts (a Cyrillic `а` for a Latin `a`) are not the same name.

A name that players without accounts use goes to the first who registers it, with one protection: when another visitor id rode under it in the last 90 days and the caller's `vid` did not, the answer is `dipakai`. The Worker asks the Durable Object for this once in a sign-up, after the limits. When the object cannot be asked (the day's messages or statistics rows are used up), the sign-up goes through. `GET nama` does not know this rule, because it does not wake the object: a name it calls free can still be refused at the sign-up.

Online mode does not enforce names. The game asks `GET nama` before a player without an account takes a name, but a page that does not ask can still ride under a registered name, and the leaderboard shows it. That is accepted.

### Passwords and sessions

Passwords and recovery codes are stored as `iterations$salt$hash`: PBKDF2-SHA256 with 100,000 iterations, the most that the Workers runtime accepts in one call (that is fewer than is recommended today, so a long password matters), and a random salt of 16 bytes each. The number is stored with the hash, so it can be raised later for new ones. An unknown name costs the same work as a wrong password and gets the same answer. A session token is 32 random bytes, stored only as its SHA-256; it ends 180 days after its last use, which is written at most once a day. An account keeps its newest 20 sessions. The recovery code has 16 characters without `0`, `O`, `1` and `I` and works once.

### Limits

| Setting | Default | Meaning |
| --- | --- | --- |
| `AKUN_BARU` | 2,000 | new accounts a day (UTC); deleted ones count |
| `HARTA_JAM` | 40,000,000 | rupiah an hour that a net worth may grow between two saves, plus 5,000,000; above it the account gets a flag and a count (`tanda`, `tandaN`). The save is stored all the same, and nothing reads the flag yet. The allowance is given for each save, so many small steps are not noticed |
| `AJAK_BARU` | 5,000 | invited newcomers written down a day (UTC); the default is in the code |
| `AKUN_DAFTAR` | 20 | sign-ups an hour per client, refused ones included (not those with a bad name or password). High, because most players are on phones and a mobile network puts many of them behind one address |
| `AKUN_MASUK` | 40 | passwords and recovery codes checked in 10 minutes per client: `masuk`, `pulih`, `sandi` and `hapus` together |
| `AKUN_SIMPAN` | 20 | saves a minute per account |
| `AKUN_NAMA` | 30 | name checks a minute per client |
| `AKUN_AJAK` | 30 | `ajak` and `ajakjadi` together in 10 minutes per client |

The last five are not in `cloudflare.config.ts`; the defaults are in the code. They use the counters of the statistics page, with the same weakness: they count per Cloudflare data centre. Players behind one address (a mobile network can put many behind one) share a limit. On a server without `STATS_KEY` they count only in the memory of each Worker instance.

### First deploy

In `server/`, with the login of the Cloudflare CLI:

1. Create the database. The answer contains its id (`uuid`):

       npx cf d1 create --name touring-fun-akun --primary-location-hint apac

2. Put the id into `cloudflare.config.ts`: `const AKUN_DB = process.env.AKUN_DB ?? "<id>";`. It is no secret.
3. Make the tables:

       npx cf d1 migrations apply <id>

4. Deploy: `npm run deploy`.
5. Check: `curl "https://vmasdani.my.id/touring-fun-mp/akun/nama?n=Budi"` answers `{"bebas":true}`.

The order matters little: without an id no database is bound, and with a database without tables the routes answer 404 `tiada` as well, so the game behaves as if there were no accounts. Nothing else of the server depends on it. Every deploy closes the open sockets once; the game connects again by itself. A later change of the tables is a new file in `migrations/`, applied before the deploy that needs it.

For a local server use any UUID as the id, in the variable `AKUN_DB`, and apply the migration with `--local --persist-to <folder>` to the folder that `cf dev` gets; the first lines of `akun_test.mjs` have the commands.

### What it costs

Rows as D1 counts them (`meta.rows_read` and `rows_written`, measured on a local server):

| Request | Rows read | Rows written |
| --- | --- | --- |
| sign-up | 6 | 6 |
| login | 14 to 18, more with many sessions (at most 20 are kept) | 2, or 3 with a new device |
| save | 4 | 1 |
| conflict | 4 | 0 |
| reading the save | 3 | 0 |
| `saya` | 2 | 0 |

The first use of a session in a day writes 2 rows more. The Workers Paid plan includes 25 billion rows read and 50 million rows written a month (then 0.001 and 1 dollar a million) and 5 GB. A thousand players who save every five minutes, all day and night, make 288,000 saves a day: 1.15 million rows read and 288,000 written. Thirty such days are 34.6 million rows read (0.14 % of what is included) and 8.6 million written (17 %). They are also 8.6 million Worker requests of the 10 million that the plan includes, so the requests would run out first (0.30 dollars a million after that). If each of them rides one hour a day it is 12,000 saves a day without any money booked, a twenty-fourth of all this (with jobs more, see below). Full saves of 32 kB fill the included 5 GB at about 150,000 accounts.

How many saves an hour of play makes: what changes while riding (fuel, kilometres) goes out every 5 minutes, which is 11 to 12 requests an hour. After money was booked the save goes out 10 s after the last booking, but at least 60 s after the save before, and the 5 minutes start again from there. Counted by playing these rules through 2,000 times with bookings at random moments of an hour: 16 saves with 9 bookings, 21 with 18 (about 9 jobs with petrol, food and events between them; 19 to 23 in nine hours of ten), 28 with 30. At most 60, for a booking every 10 to 60 s. With 21 a thousand players who ride an hour a day make 21,000 saves a day, 630,000 a month: 6 % of the included requests, 2.5 million rows read and 630,000 written.

A password hash took about 75 ms of processor time in a local run on the user's laptop; not measured on Cloudflare. A login is one hash, a sign-up and a change of password two, a recovery three. The plan includes 30 million ms a month, about 400,000 logins at that speed.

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
| `{"t":"st","a":"bromo","b":"r3","m":5200,"s":410,"f":7,"n":"Budi","o":0,"ks":380,"kb":{"tugas":[3,210000],"bensin":[1,-28000]},"kt":[1,0,0],"kp":[2,3,"120010"]}` | statistics: area, bike, metres and seconds ridden in this visit, places found, the name the player chose or `""`, 1 while online. Every 180 s while the page is visible and something changed, and when the page is hidden or left. The server takes one in 20 s and drops the others silently. The last four are the career and optional; each says how the visit stands so far, not what is new. `ks`: seconds ridden in the career; it is there also without a career, as 0, and the other three only when the career was played in the visit. `kb`: for each reason of a booking how many and their sum in rupiah; at most 24 reasons of 1 to 12 lower-case letters, digits or `_`, 1 to 10,000 bookings, sums up to 100 billion either way. `kt`: tows, pushes, faints, also those that cost nothing. `kp`: step of the balance (0 below zero, 1 below 1 million, 2 below 5, 3 below 20, 4 below 100, 5 below 500, 6 above), bikes owned (1 to 200), and the levels of engine, ECU, breathing, gearing, energy and tyres as six digits (0 to 3, gearing 0 to 2). Every number must be whole and inside its bounds (`s` and `ks` two days, `m` 20,000 km, `f` 2,000), or it is left out and the value from before stays; a list with more than 24 reasons is left out whole. A text message may have 1,200 characters. Servers from before the career's numbers drop one of more than 600, so the game keeps to 600 and leaves out the smallest sums. |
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
