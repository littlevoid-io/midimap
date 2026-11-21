// Draws a `state` snapshot: the cells of the controls, the tab of the group of the selected control, and the footer.
const HINT = "Drop a parameter or an operator on a control";
const grid = document.getElementById("grid");
const tab = document.getElementById("tab");
const cells = new Map();

function createCell(name, select) {
  const cell = document.createElement("button");
  cell.dataset.control = name;
  cell.innerHTML = "<i></i><div><small></small><b></b></div><span></span>";
  cell.addEventListener("click", () => select(name));
  grid.append(cell);
  cells.set(name, cell);
  return cell;
}

// Whether `control` is in the group of `lead`: the group of the map with its name, or the auto group.
function inGroup(control, lead) {
  return Boolean(lead?.group) && control.group === lead.group && control.auto === lead.auto;
}

function updateCell(cell, control, selected, grouped) {
  cell.className = `cell ${control.kind}`;
  cell.classList.toggle("bound", control.target !== "");
  cell.classList.toggle("auto", control.auto);
  cell.classList.toggle("grouped", grouped);
  cell.classList.toggle("selected", selected);
  cell.style.gridRow = control.row;
  cell.style.gridColumn = control.column;
  cell.style.setProperty("--color", control.color ? `#${control.color}` : "transparent");
  cell.style.setProperty("--position", control.position ?? 0);
  cell.querySelector("small").textContent = control.control;
  cell.querySelector("b").textContent = control.label;
  cell.querySelector("span").textContent = control.text;
}

function renderCells(next, lead, select) {
  const names = new Set(next.controls.map((control) => control.control));
  for (const [name, cell] of cells) {
    if (names.has(name)) continue;
    cell.remove();
    cells.delete(name);
  }
  for (const control of next.controls) {
    const cell = cells.get(control.control) ?? createCell(control.control, select);
    const flags = [control.control === next.selected, inGroup(control, lead)];
    const key = JSON.stringify([control, flags]);
    if (cell.dataset.key !== key) updateCell(cell, control, ...flags);
    cell.dataset.key = key;
  }
  grid.style.setProperty("--columns", Math.max(1, ...next.controls.map((control) => control.column)));
  grid.style.setProperty("--rows", Math.max(1, ...next.controls.map((control) => control.row)));
}

// The tab of the group of the selected control (`lead`), on the first cell of the group.
function renderTab(next, lead) {
  const first = cells.get(next.controls.find((control) => inGroup(control, lead))?.control);
  tab.hidden = !first;
  if (!first) return;
  tab.dataset.key = lead.group;
  tab.classList.toggle("auto", lead.auto);
  tab.querySelector("span").textContent = lead.group;
  tab.style.left = `${first.offsetLeft}px`;
  tab.style.top = `${first.offsetTop}px`;
}

function renderInfo(next, selected) {
  document.getElementById("status").textContent = next.status;
  document.getElementById("page").textContent = `Page ${next.page} / ${next.pages}`;
  document.getElementById("control").textContent = selected?.control ?? "";
  document.getElementById("target").textContent = selected ? selected.target || `not mapped. ${HINT}` : HINT;
  const value = [selected?.label, selected?.text, selected?.auto ? "(auto)" : ""].filter(Boolean).join(" ");
  document.getElementById("value").textContent = selected?.target ? value : "";
  document.getElementById("clear").disabled = !selected?.target;
}

// Draws `next`; a click on a cell calls `select(control)`.
export function render(next, select) {
  const selected = next.controls.find((control) => control.control === next.selected);
  renderCells(next, selected, select);
  renderTab(next, selected);
  renderInfo(next, selected);
}

// The group the tab shows, for an edit of it.
export function tabGroup() {
  return { key: tab.dataset.key, auto: tab.classList.contains("auto") };
}
