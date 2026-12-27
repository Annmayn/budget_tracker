import type { Category } from './api.ts'

export function moveTo(ids: number[], id: number, index: number): number[] {
  const moved = ids.filter((other) => other !== id)
  moved.splice(index, 0, id)
  return moved
}

/** The categories with these ids first, in this order. */
export function sortByIds(categories: Category[], ids: number[]): Category[] {
  const sorted = ids.flatMap((id) => categories.filter((category) => category.id === id))
  return [...sorted, ...categories.filter((category) => !ids.includes(category.id))]
}
