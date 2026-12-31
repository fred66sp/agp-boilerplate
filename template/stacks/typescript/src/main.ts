import { greet } from "./greet.ts";

const app = document.querySelector<HTMLDivElement>("#app");
if (app) {
  app.textContent = greet("mundo");
}
