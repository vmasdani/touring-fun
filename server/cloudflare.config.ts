import { bindings, defineConfig, exports, triggers } from "cf/config";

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
			// limits that keep the server inside the Workers Free plan (see worker.js and README.md)
			MAX_ONLINE: bindings.text("12"),
			SESSION_MIN: bindings.text("30"),
			DAY_MESSAGES: bindings.text("1500000"),
			MAX_SOCKETS: bindings.text("300"),
			IDLE_SEC: bindings.text("90"),
			// statistics: rows written and rows read a day, new visits a day (see README.md)
			STATS_WRITES: bindings.text("30000"),
			STATS_READS: bindings.text("1500000"),
			STATS_VISITS: bindings.text("1000"),
			DUNIA: bindings.durableObject({ worker: "touring-fun-mp", exportName: "Dunia" }),
		},
		exports: { Dunia: exports.durableObject({ storage: "sqlite" }) },
	},
});
