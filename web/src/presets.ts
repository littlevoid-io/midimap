// Which preset actions of the page are enabled (`docs/presets.md`, Actions): Rename with a current preset; Save and
// Reset while the values or the map also differ from it. The live state has none of them.
export type PresetActions = { rename: boolean; save: boolean; reset: boolean }

// The label of the live state: free edits without a preset (`preset` '').
export const LIVE = 'Live'

// `preset`: the current preset ('' for the live state); `differs`: the values or the map differ from it.
export function enabled(preset: string, differs: boolean): PresetActions {
  const current = preset !== ''
  return { rename: current, save: current && differs, reset: current && differs }
}
