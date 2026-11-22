// The symbols of the page itself (buttons, marks, badges): glyphs of the Material Symbols font (Rounded) by code
// point, like the printed icons of `icons.ts`. `GLYPHS`: every character the build keeps in the font (`symbols.ts`).
import { ICONS } from './icons'

export const SYMBOLS = {
  add: 0xe145,
  remove: 0xe15b,
  help: 0xe8fd,
  // Where the controls are at the device (pickup).
  position: 0xe55c, // my_location
  pin: 0xf027, // keep
  unpin: 0xe6f9, // keep_off
  sort: 0xe8d5, // swap_vert
  save: 0xe161,
  delete: 0xe92e,
  group: 0xf609, // stack
  ungroup: 0xf608, // stack_off
  // Open the parameters of the operators.
  parameters: 0xe429, // tune
  // Bind controls to their default again.
  restore: 0xe8ba, // settings_backup_restore
  // Curves that differ.
  curves: 0xe6e1, // show_chart
  replaced: 0xe8d4, // swap_horiz
  moved: 0xe5c8, // arrow_forward
  busy: 0xe9d0, // progress_activity
}

export type SymbolName = keyof typeof SYMBOLS

export const GLYPHS = [...Object.values(ICONS).map((icon) => icon.glyph), ...Object.values(SYMBOLS).map(glyphOf)].join(
  '',
)

export function glyphOf(code: number): string {
  return String.fromCodePoint(code)
}
