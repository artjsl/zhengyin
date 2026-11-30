import { load, run } from "./asr.js";

self.postMessage({ type: "alive" });
self.onmessage = async (e) => {
  const d = e.data;
  try {
    await load(d.model,
      (loaded, total) => self.postMessage({ type: "progress", loaded, total }),
      (stage) => self.postMessage({ type: "stage", stage }));
    if (d.type === "load") { self.postMessage({ type: "ready" }); return; }
    self.postMessage({ type: "busy" });
    const text = await run(d.model, d.audio);
    self.postMessage({ type: "result", id: d.id, text });
  } catch (err) {
    self.postMessage({ type: "error", id: d.id, message: String((err && err.message) || err), stack: String((err && err.stack) || "").slice(0, 400) });
  }
};
