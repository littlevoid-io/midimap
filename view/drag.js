// Drags inside the map and the drop zones. A bound cell dragged onto another control moves its binding there: dropped
// on the left edge of a cell, or in the gap before it, the binding is inserted; anywhere else on the cell it replaces
// the binding. The tab of a group, dragged by its label, moves the group to start at a control.
const THRESHOLD = 6;
const EDGE = 0.25;
const GAP = 8;
// Where a cell is looked for around a point (x offset, y offset, in the gap before the cell): at the point, then, for
// a point in a gap of the grid, right of it, below it and below right. So a drag never crosses a place without a
// control between two cells.
const NEAR = [[0, 0, false], [GAP, 0, true], [0, GAP, false], [GAP, GAP, true]];
let drag = null;

// The cell at a point, also under the group tab.
function cellAt(x, y) {
  return document.elementsFromPoint(x, y).find((element) => element.classList.contains("cell")) ?? null;
}

// The control at a point of the page, and whether the point asks for an insert before it.
export function zoneAt(x, y) {
  for (const [right, down, gap] of NEAR) {
    const cell = cellAt(x + right, y + down);
    if (!cell) continue;
    const box = cell.getBoundingClientRect();
    return { control: cell.dataset.control, insert: gap || (x - box.left) / box.width < EDGE };
  }
  return { control: "", insert: false };
}

// Marks the cell of `zone` as the place of an insert, with a bar on its left. No mark: null, or a drop that replaces
// (the preview marks what it changes).
export function mark(zone, inserts = true) {
  for (const cell of document.querySelectorAll(".cell.before")) cell.classList.remove("before");
  if (!zone?.control || !inserts || !zone.insert) return;
  document.querySelector(`.cell[data-control="${zone.control}"]`)?.classList.add("before");
}

// Marks the controls of `changes` (the preview of an edit) by kind, in the color their binding will have.
export function markChanges(changes) {
  for (const cell of document.querySelectorAll(".cell[data-change]")) delete cell.dataset.change;
  for (const change of changes) {
    const cell = document.querySelector(`.cell[data-control="${change.control}"]`);
    if (!cell) continue;
    cell.dataset.change = change.kind;
    cell.style.setProperty("--change", `#${change.color}`);
  }
}

function originOf(target) {
  const cell = target.closest?.(".cell.bound");
  if (cell) return { source: cell.dataset.control };
  const tab = target.closest?.("#tab");
  return tab && !target.closest("button") ? { group: true } : null;
}

function start(event) {
  const origin = originOf(event.target);
  drag = origin && { origin, x: event.clientX, y: event.clientY, active: false };
}

function move(event, report) {
  if (!drag) return;
  drag.active ||= Math.hypot(event.clientX - drag.x, event.clientY - drag.y) > THRESHOLD;
  if (!drag.active) return;
  const zone = zoneAt(event.clientX, event.clientY);
  mark(zone, !drag.origin.group);
  report(drag.origin, zone, false);
}

function end(event, report) {
  report(drag?.active ? drag.origin : null, zoneAt(event.clientX, event.clientY), true);
  drag = null;
  mark(null);
}

// Calls `report(origin, zone, drop)` while a bound cell (`origin.source`) or the group tab (`origin.group`) is
// dragged over `zone`, and with `drop` when it is released there. A press without a drag, and a drag the browser
// cancels, end with origin null. Pointer events: mouse, touch and pen.
export function watchDrags(report) {
  addEventListener("pointerdown", start);
  addEventListener("pointermove", (event) => move(event, report));
  addEventListener("pointerup", (event) => end(event, report));
  addEventListener("pointercancel", (event) => {
    drag = null;
    end(event, report);
  });
}
