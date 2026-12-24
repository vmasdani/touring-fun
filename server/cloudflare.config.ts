import { bindings, defineConfig, exports, triggers } from "cf/config";

// Touring Fun multiplayer server (worker.js). Local run: npm run dev. Deploy: npm run deploy. Not needed to play offline.
export default defineConfig({
	worker: {
		name: "touring-fun-mp",
		compatibilityDate: "2026-11-28",
		entrypoint: "worker.js",
		workersDev: false,
		// same host as the game, so the page reaches it at wss://<host>/touring-fun-mp/ws
		triggers: [triggers.fetch({ pattern: "vmasdani.my.id/touring-fun-mp/*", zone: "vmasdani.my.id" })],
		env: {
			// pages that may connect, separated by commas
			ORIGINS: bindings.text("https://vmasdani.my.id"),
			// limits that keep the server inside the Workers Free plan (see worker.js and README.md)
			MAX_ONLINE: bindings.text("12"),
			SESSION_MIN: bindings.text("30"),
			DAY_MESSAGES: bindings.text("1500000"),
			MAX_SOCKETS: bindings.text("300"),
			IDLE_SEC: bindings.text("90"),
			DUNIA: bindings.durableObject({ worker: "touring-fun-mp", exportName: "Dunia" }),
		},
		exports: { Dunia: exports.durableObject({ storage: "sqlite" }) },
	},
});
