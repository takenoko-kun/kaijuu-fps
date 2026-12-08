import * as Tone from "tone";

/** Compatibility adapter for the existing pooled synth / SE implementation. */
export function installTone(): void {
  Object.assign(window, { Tone });
}
