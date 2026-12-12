import { fetchPackedCreature as fetchPackedGlb } from "../preview/packed-creature";

type ModelTransport = { url: URL; packed: boolean };

export function packedTownModelIds(input: unknown, knownIds: ReadonlySet<string>): ReadonlySet<string> {
  const manifest = input as { version?: unknown; buildings?: unknown; landmarks?: unknown } | null;
  const ids = new Set<string>();
  if (manifest?.version !== 1 || !Array.isArray(manifest.buildings)) return ids;
  for (const value of [...manifest.buildings, ...(Array.isArray(manifest.landmarks) ? manifest.landmarks : [])]) {
    if (!value || typeof value !== "object") continue;
    const row = value as { id?: unknown; model?: unknown; packed?: unknown };
    if (typeof row.id === "string" && knownIds.has(row.id) && row.model === row.id + ".glb" && row.packed === true) ids.add(row.id);
  }
  return ids;
}

export function townModelTransport(root: URL, name: string, packed: boolean): ModelTransport {
  if (!/^[a-z0-9][a-z0-9_-]*\.glb$/i.test(name)) throw new Error("Invalid local town model name.");
  return { url: new URL(name, root), packed };
}

export async function townModelSource(transport: ModelTransport, signal?: AbortSignal): Promise<string | Uint8Array> {
  return transport.packed ? fetchPackedGlb(transport.url, signal) : transport.url.href;
}
