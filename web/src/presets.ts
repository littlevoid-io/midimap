// Which preset actions of the page are enabled (`docs/presets.md`, Actions): New always; Rename and Delete with a
// current preset; Save and Reset while the surface also differs from it.
export type PresetActions = { create: boolean; rename: boolean; save: boolean; reset: boolean; remove: boolean }

// `preset`: the current preset ('' for none); `differs`: the surface differs from it.
export function enabled(preset: string, differs: boolean): PresetActions {
  const current = preset !== ''
  return { create: true, rename: current, save: current && differs, reset: current && differs, remove: current }
}
