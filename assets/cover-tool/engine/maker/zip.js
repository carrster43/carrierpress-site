// Carrier Press cover engine, maker/zip.js (compression and checksum only). Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
async function pipe(bytes, transform) {
  return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(transform)).arrayBuffer());
}
export const inflate = (b) => pipe(b, new DecompressionStream("deflate-raw"));
export const deflate = (b) => pipe(b, new CompressionStream("deflate-raw"));
export const zlib = (b) => pipe(b, new CompressionStream("deflate"));

let table = null;
export function crc32(b, seed = 0) {
  if (!table) {
    table = new Uint32Array(256);
    for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; table[n] = c >>> 0; }
  }
  let c = ~seed >>> 0;
  for (let i = 0; i < b.length; i++) c = table[(c ^ b[i]) & 255] ^ (c >>> 8);
  return ~c >>> 0;
}
