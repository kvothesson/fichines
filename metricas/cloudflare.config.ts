// Worker de métricas de Los Fichines: recibe eventos anónimos y da el resumen con clave.
import { bindings, defineConfig } from "cf/config";
import * as entrypoint from "./worker.js" with { type: "cf-worker" };

export default defineConfig({
	worker: {
		name: "fichines-metricas",
		compatibilityDate: "2026-11-13",
		entrypoint,
		env: {
			DB: bindings.d1({ id: "bf0dd42d-5909-4f46-b966-4c880ffc6fcb", name: "fichines-metricas" }),
		},
	},
});
