// Which preset actions of the page are enabled (`docs/presets.md`, Actions): New always; Rename and Delete with a
// current preset; Save and Reset while the surface also differs from it. The live state has none of them.
export type PresetActions = { create: boolean; rename: boolean; save: boolean; reset: boolean; remove: boolean }

// The label of the live state: free edits without a preset (`preset` '').
export const LIVE = 'Live'

// `preset`: the current preset ('' for the live state); `differs`: the surface differs from it.
export function enabled(preset: string, differs: boolean): PresetActions {
  const current = preset !== ''
  return { create: true, rename: current, save: current && differs, reset: current && differs, remove: current }
}
