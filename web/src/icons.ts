// The icons a profile can print on a control (`icon` column), each a symbol of the Material Symbols font (Rounded) by
// its code point; the build cuts the font to these (`symbols.ts`). `hollow`: how the icon draws at rest for a pulse, a
// momentary or an action: `fill` the outline of the symbol (`FILL` 0), `stroke` a line around the symbol (a chevron
// is the same at every `FILL`).
export type Icon = { glyph: string; hollow: 'fill' | 'stroke' }

const symbol = (code: number, hollow: Icon['hollow']): Icon => ({ glyph: String.fromCodePoint(code), hollow })

export const ICONS = {
  'chevron-up': symbol(0xe316, 'stroke'), // keyboard_arrow_up
  'chevron-down': symbol(0xe313, 'stroke'), // keyboard_arrow_down
  'chevron-left': symbol(0xe314, 'stroke'), // keyboard_arrow_left
  'chevron-right': symbol(0xe315, 'stroke'), // keyboard_arrow_right
  circle: symbol(0xe061, 'fill'), // fiber_manual_record
  play: symbol(0xe037, 'fill'), // play_arrow
  square: symbol(0xe047, 'fill'), // stop
}

export type IconName = keyof typeof ICONS

export function isIcon(name: string): name is IconName {
  return Object.hasOwn(ICONS, name)
}
