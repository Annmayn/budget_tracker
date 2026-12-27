import type { Category } from './api.ts'

export function moveTo(ids: number[], id: number, index: number): number[] {
  const moved = ids.filter((other) => other !== id)
  moved.splice(index, 0, id)
  return moved
}

/**
 * The categories in the order of these ids. One without an id here, such as one added
 * while the order was being saved, goes last.
 */
export function sortByIds(categories: Category[], ids: number[]): Category[] {
  const places = new Map(ids.map((id, index) => [id, index]))
  const getPlace = ({ id }: Category) => places.get(id) ?? ids.length
  return [...categories].sort((a, b) => getPlace(a) - getPlace(b))
}
