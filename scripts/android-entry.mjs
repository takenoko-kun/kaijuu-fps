import { copyFile } from "node:fs/promises";
await copyFile(new URL("../dist/babylon.html", import.meta.url), new URL("../dist/index.html", import.meta.url));
console.log("Android test build: Babylon entry selected.");
