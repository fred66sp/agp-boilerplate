import { defineConfig } from "vitest/config";

// Vitest comparte esta configuración; las pruebas de interfaz declaran jsdom en su cabecera.
export default defineConfig({
  test: {
    include: ["src/**/*.test.ts"],
    environment: "node",
  },
});
