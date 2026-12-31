import { describe, expect, it } from "vitest";
import { greet } from "./greet.ts";

describe("greet", () => {
  it("saluda por su nombre", () => {
    expect(greet("Ada")).toBe("Hola, Ada");
  });
});
