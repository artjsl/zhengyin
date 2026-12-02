// 手機內建語音辨識：transformers.js + Whisper
// 程式庫與 WebAssembly 從本站載入；模型檔先從 Hugging Face 下載（公開的開源模型），
// 失敗時改用本站 models/（GitHub Pages 版才有，Cloudflare Pages 單檔上限 25 MiB 放不下）。
const BASE = new URL("./", import.meta.url).href;
let T = null, asr = null, cur = null, loading = null;

async function lib() {
  if (T) return T;
  T = await import(BASE + "vendor/transformers.min.js");
  T.env.localModelPath = BASE + "models/";
  const wasm = T.env.backends.onnx.wasm;
  wasm.wasmPaths = BASE + "vendor/";
  wasm.numThreads = 1;
  wasm.proxy = false;
  try { if (typeof caches === "undefined") T.env.useBrowserCache = false; else await caches.keys(); }
  catch (e) { T.env.useBrowserCache = false; }
  return T;
}

export async function load(model, onProgress, onStage) {
  if (asr && cur === model) return asr;
  if (loading && cur === model) return loading;
  cur = model; asr = null;
  loading = (async () => {
    onStage && onStage("lib");
    const t = await lib();
    onStage && onStage("model");
    const attempt = async (source) => {
      t.env.allowRemoteModels = source === "remote";
      t.env.allowLocalModels = source === "local";
      const files = {};
      return t.pipeline("automatic-speech-recognition", model, {
        dtype: "q8", device: "wasm",
        progress_callback: (e) => {
          if (e.status === "progress" && e.total) {
            files[e.file] = [e.loaded, e.total];
            let l = 0, tt = 0; for (const k in files) { l += files[k][0]; tt += files[k][1]; }
            onProgress && onProgress(l, tt);
          }
        }
      });
    };
    let p;
    try { p = await attempt("remote"); }
    catch (e1) {
      try { p = await attempt("local"); }
      catch (e2) { throw new Error("Hugging Face: " + (e1 && e1.message || e1) + " / local: " + (e2 && e2.message || e2)); }
    }
    asr = p; return p;
  })();
  try { return await loading; }
  catch (e) { asr = null; cur = null; loading = null; throw e; }
}

export async function run(model, audio) {
  const a = await load(model);
  const secs = audio.length / 16000;
  const out = await a(audio, { language: "chinese", task: "transcribe", chunk_length_s: 30, stride_length_s: 5,
    max_new_tokens: Math.min(220, Math.round(24 + secs * 12)), no_repeat_ngram_size: 5 });
  let text = (out && out.text) || "";
  // 移除幻覺造成的重複片段（同一段文字連續出現 3 次以上）
  text = text.replace(/(.{2,12}?)\1{2,}/g, "$1");
  // Whisper 在雜音／靜音時常「幻聽」出字幕署名、訂閱提示等，括號內容也一併去掉
  text = text.replace(/[（(\[【][^）)\]】]*[）)\]】]/g, "").trim();
  if (/字幕|訂閱|订阅|點贊|点赞|點讚|打賞|打赏|Amara|謝謝觀看|谢谢观看|感謝觀看|感谢观看|請不吝|请不吝/i.test(text)) text = "";
  return text;
}
