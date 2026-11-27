# Pages and pins

Pages of the map and pinned rows, which stay on every page. Panel page maps: [panel.md](panel.md#page-maps).

## Pages

- Pages are numbered from 1; a map row on page `n` makes page `n`. Rows without a page are on every page.
- The page after the last one (the draft) is empty, to fill by drop.
- The next-page button and `Page` reach it; the device's page buttons stay on pages with rows.
- Add (`+` after the page maps): shows the draft; new pages are made at the end only.
- Move (drag a page map): the page takes the new place; the pages between move one toward the gap.
- A move renumbers page rows and auto rows; rows without a page and pinned rows stay.
- A group spanning pages keeps each row on its page, under the new number.
- After a move the page shown stays shown, under its new number. One move is one undo step.
- The draft does not move. Presets keep their saved page order: a move marks the map as differing.
- Remove (`-` of a page map): deletes that page's rows, any page; later pages move back.
- After a remove the page shown stays, renumbered; removing the page shown shows the page before.
- Removed auto rows: their pars get no control again in the auto group.
- Rows without a page stay. Pages are added, moved and removed on the panel only, not by actions.
- Page actions: `page.next`, `page.previous`, `page.first`, `page.last` ([actions](actions.md)); XL3 defaults: [layers](layers.md#defaults).
- The last page: the last one with rows, not the draft.
- Removing the only page deletes its page rows; removing a page keeps pinned rows.
- A group spanning pages can end with its pages out of order; a later sort starts from its earliest page.
- A row without a page moves on every page: it can land on a control bound on another page.

## Pins

- Pinned rows keep their controls on every page; a pinned cell has a pin mark.
- Rows of other pages on those controls move to the next free control of their kind.
- No room on the page: to the next page with room, else a new page at the end.
- A group is not split: its rows of that page move together.
- A row without a page needs a control free on every page; none: `No remaining space left to pin`.
- A group spanning pages is laid out once, parameter order, from its first control.
- Refused when a kind has fewer free controls than the group has rows: `Too large to pin`.
- A refused edit: its note in the footer in `--color-warning`, while hovered and 6 s after; 6 s after a click.
- A group whose pin is refused has a muted pin button; a click shows the note again.
- Bindings and selections: no muted button; the note shows on hover only.
- Nothing lands on a pinned control: drops, moves, inserts, group moves, auto-map skip it.
- A drop on it does nothing: footer `Pinned: unpin to change`, cursor `not-allowed`.
- Pinned bindings and groups do not move or sort; clear, color, remove work.
- A par joining a pinned group is pinned, or stays out without a free control.
- Unpin: the rows get the page shown.
- A group moved to another page by a pin keeps its controls where they are free: it can end with gaps.
- A dropped par that is pinned elsewhere gets a page row too: both controls drive it.
