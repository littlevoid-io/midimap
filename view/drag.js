// Drags inside the map and the drop zones. A bound cell dragged onto another control moves its binding there: dropped
// on the left edge of a cell, or in the gap before it, the binding is inserted; anywhere else on the cell it replaces
// the binding. The tab of an auto group, dragged by its label, moves the group to start at a control.
const THRESHOLD = 6;
const EDGE = 0.25;
const GAP = 8;
let drag = null;

function cellAt(x, y) {
  return document.elementFromPoint(x, y)?.closest(".cell") ?? null;
}

// The control at a point of the page, and whether the point asks for an insert before it.
export function zoneAt(x, y) {
  const cell = cellAt(x, y);
  const next = cell ?? cellAt(x + GAP, y);
  if (!next) return { control: "", insert: false };
  const box = next.getBoundingClientRect();
  return { control: next.dataset.control, insert: !cell || (x - box.left) / box.width < EDGE };
}

// Marks the cell of `zone` as the place of a drop (null: none): an insert before it when `inserts`, else the cell.
export function mark(zone, inserts = true) {
  for (const cell of document.querySelectorAll(".cell.over, .cell.before")) cell.classList.remove("over", "before");
  if (!zone?.control) return;
  const cell = document.querySelector(`.cell[data-control="${zone.control}"]`);
  cell?.classList.add(inserts && zone.insert ? "before" : "over");
}

function originOf(target) {
  const cell = target.closest?.(".cell.bound");
  if (cell) return { source: cell.dataset.control };
  const tab = target.closest?.("#tab");
  return tab && !target.closest("button") ? { group: tab.dataset.key } : null;
}

function start(event) {
  const origin = originOf(event.target);
  drag = origin && { origin, x: event.clientX, y: event.clientY, active: false };
}

function move(event) {
  if (!drag) return;
  drag.active ||= Math.hypot(event.clientX - drag.x, event.clientY - drag.y) > THRESHOLD;
  if (drag.active) mark(zoneAt(event.clientX, event.clientY), !drag.origin.group);
}

function end(event, drop) {
  const zone = zoneAt(event.clientX, event.clientY);
  if (drag?.active && zone.control && zone.control !== drag.origin.source) drop(drag.origin, zone);
  drag = null;
  mark(null);
}

// Calls `drop(origin, zone)` when a bound cell (`origin.source`) or a group tab (`origin.group`) was dragged onto a
// control.
export function watchDrags(drop) {
  addEventListener("mousedown", start);
  addEventListener("mousemove", move);
  addEventListener("mouseup", (event) => end(event, drop));
}
