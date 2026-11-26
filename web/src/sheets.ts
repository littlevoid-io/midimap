// The styles of the panel as constructed sheets, adopted by the tree the panel renders in: nothing goes into the
// `<head>` of a page. The components compile in custom element mode (`vite.config.ts`): their styles come as strings
// on each component (`styles`), not as style elements.
import tailwind from './styles.css?inline'

const components = import.meta.glob<{ styles?: string[] }>('./components/**/*.vue', { eager: true, import: 'default' })

// A sheet and the tree that adopted it.
export type Adopted = [tree: Document | ShadowRoot, sheet: CSSStyleSheet]

function sheetOf(text: string): CSSStyleSheet {
  const sheet = new CSSStyleSheet()
  sheet.replaceSync(text)
  return sheet
}

// Fonts and registered properties act only in a sheet of the document, not in one of a shadow root.
function documentRules(sheet: CSSStyleSheet): string {
  const rules = [...sheet.cssRules].filter((rule) => rule instanceof CSSFontFaceRule || rule instanceof CSSPropertyRule)
  return rules.map((rule) => rule.cssText).join('\n')
}

// Adds the styles of the panel to `tree`; to the document as well for a shadow root.
export function adoptStyles(tree: Document | ShadowRoot): Adopted[] {
  const styles = Object.values(components).flatMap((component) => component.styles ?? [])
  const panel = sheetOf([...styles, tailwind].join('\n'))
  const adopted: Adopted[] = [[tree, panel]]
  if (tree !== document) adopted.push([document, sheetOf(documentRules(panel))])
  for (const [target, sheet] of adopted) target.adoptedStyleSheets = [...target.adoptedStyleSheets, sheet]
  return adopted
}

export function dropStyles(adopted: Adopted[]): void {
  for (const [tree, sheet] of adopted) tree.adoptedStyleSheets = tree.adoptedStyleSheets.filter((one) => one !== sheet)
}
