// The deployment transport is lossless; the GLB's glTF root stays the original folder.
const MAX_PREVIEW_BYTES = 32 * 1024 * 1024;
const isGzip = (bytes: Uint8Array) => bytes[0] === 0x1f && bytes[1] === 0x8b;
function checkGlb(bytes: Uint8Array) {
  if (bytes.length < 20 || bytes.length > MAX_PREVIEW_BYTES) throw new Error("モデルのサイズが不正です。");
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (view.getUint32(0, true) !== 0x46546c67 || view.getUint32(4, true) !== 2 || view.getUint32(8, true) !== bytes.length) {
    throw new Error("モデルデータの形式が不正です。");
  }
  return bytes;
}

export async function fetchPackedCreature(file: URL, signal?: AbortSignal) {
  const packed = new URL(file);
  packed.pathname += ".gz";
  const response = await fetch(packed, { credentials: "same-origin", signal });
  if (!response.ok) throw new Error(`モデルを取得できませんでした（${response.status}）。`);
  if (!response.body) throw new Error("モデルデータが空です。");
  const reader = response.body.getReader();
  async function consume(stream: ReadableStreamDefaultReader<Uint8Array>) {
    const parts: Uint8Array[] = [];
    let size = 0;
    try {
      while (true) {
        signal?.throwIfAborted();
        const part = await stream.read();
        if (part.done) break;
        size += part.value.length;
        if (size > MAX_PREVIEW_BYTES) throw new Error("モデルのサイズが上限を超えました。");
        parts.push(part.value);
      }
    } catch (error) { await stream.cancel().catch(() => {}); throw error; }
    finally { stream.releaseLock(); }
    if (parts.length === 1) return parts[0];
    const data = new Uint8Array(size);
    let offset = 0;
    for (const part of parts) { data.set(part, offset); offset += part.length; }
    return data;
  }
  const data = await consume(reader);
  if (!isGzip(data)) return checkGlb(data); // Hosts can apply Content-Encoding themselves.
  if (typeof DecompressionStream === "undefined") throw new Error("高精細モデルの展開には新しいブラウザが必要です。");
  const decoded = new Blob([new Uint8Array(data)]).stream().pipeThrough(new DecompressionStream("gzip")).getReader();
  return checkGlb(await consume(decoded));
}
