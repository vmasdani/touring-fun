import { bindings, defineConfig, exports, triggers } from "cf/config";

// The id of the D1 database with the player accounts (README.md, "Accounts and saves"). Empty: no database is bound, the account routes answer 404 and everything else works. The variable AKUN_DB replaces it on a local run.
declare const process: { env: Record<string, string | undefined> };
const AKUN_DB = process.env.AKUN_DB ?? "dc26b1a5-4a1c-4dcf-98aa-b79ab4cf3da7";

// Touring Fun multiplayer server (worker.js). Local run: npm run dev. Deploy: npm run deploy. Not needed to play offline.
export default defineConfig({
	worker: {
		name: "touring-fun-mp",
		compatibilityDate: "2026-11-28",
		entrypoint: "worker.js",
		workersDev: false,
		// same host as the game, so the page reaches it at wss://<host>/touring-fun-mp/ws
		triggers: [
			triggers.fetch({ pattern: "vmasdani.my.id/touring-fun-mp/*", zone: "vmasdani.my.id" }),
			triggers.fetch({ pattern: "vmasdani.my.id/touring-fun/stats*", zone: "vmasdani.my.id" }), // the owner's statistics page (stats.js); needs the secret STATS_KEY, see README.md
		],
		env: {
			// pages that may connect, separated by commas
			ORIGINS: bindings.text("https://vmasdani.my.id"),
			// limits that bound what a day can cost on the Workers Paid plan (see worker.js and README.md)
			DAY_MESSAGES: bindings.text("20000000"),
			MAX_SOCKETS: bindings.text("2000"),
			// who is still there: a rider silent for IDLE_SEC goes offline, a page without a ping for STALE_SEC is closed; the alarm looks every SWEEP_SEC while somebody is online
			IDLE_SEC: bindings.text("90"),
			SWEEP_SEC: bindings.text("120"),
			STALE_SEC: bindings.text("300"),
			// statistics: rows written and rows read a day (each about 1.2 times a thirtieth of what the plan includes a month), new visits a day (see README.md)
			STATS_WRITES: bindings.text("2000000"),
			STATS_READS: bindings.text("1000000000"),
			STATS_VISITS: bindings.text("50000"),
			// accounts: new ones a day (UTC), and how fast a net worth may grow (rupiah an hour) before the account gets a quiet flag
			AKUN_BARU: bindings.text("2000"),
			HARTA_JAM: bindings.text("40000000"),
			...(AKUN_DB ? { DB: bindings.d1({ name: "touring-fun-akun", id: AKUN_DB }) } : {}),
			DUNIA: bindings.durableObject({ worker: "touring-fun-mp", exportName: "Dunia" }),
		},
		exports: { Dunia: exports.durableObject({ storage: "sqlite" }) },
	},
});
