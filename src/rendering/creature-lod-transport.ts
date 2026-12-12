import {fetchPackedCreature} from "../preview/packed-creature";
declare const __COLOSSUS_PACKED_GAME_LODS__: boolean;
export const packedGameCreatureLods = typeof __COLOSSUS_PACKED_GAME_LODS__ !== "undefined" && __COLOSSUS_PACKED_GAME_LODS__;

/** Game and comparison views use the same logical file and texture directory. */
export async function creatureLodTransport(file: URL,signal?: AbortSignal,packed=packedGameCreatureLods) {
  const input = packed ? await fetchPackedCreature(file,signal) : file.href;
  signal?.throwIfAborted();
  return {input,options:{pluginExtension:".glb",...(packed?{
    name:file.pathname.split("/").pop(),rootUrl:new URL(".",file).href,
  }:{})}};
}
