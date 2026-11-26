// The classes of the menu of a control (`ActionMenu`): its plates look like the popovers (`ColorMenu`, `PresetMenu`).
// A plate with submenus does not scroll: they sit inside it (`ActionSections`). A list of actions scrolls.
export const PLATE =
  'z-20 flex min-w-44 flex-col rounded-plate bg-glass p-1.5 inset-ring inset-ring-hair-2 backdrop-blur-glass'
export const LIST = `${PLATE} max-h-80 overflow-y-auto`
export const HEADING = 'flex h-6 shrink-0 items-center px-1.5 text-label font-medium text-ink-3 select-none'
export const ITEM =
  'flex h-7 shrink-0 cursor-default items-center gap-1.5 rounded-control pr-2 pl-1.5 text-label text-ink-2 outline-none select-none data-disabled:text-ink-3 data-highlighted:bg-white/14 data-highlighted:text-ink-1 data-[state=open]:bg-white/14'
