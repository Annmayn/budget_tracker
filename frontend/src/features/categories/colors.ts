// The colours of `index.css` that start with `--category-`. A backend test checks both.
export const COLORS = [
  'orange',
  'amber',
  'teal',
  'blue',
  'indigo',
  'purple',
  'pink',
  'brown',
  'slate',
  'ink',
]

export function getColorValue(color: string): string {
  return `var(--category-${color})`
}
