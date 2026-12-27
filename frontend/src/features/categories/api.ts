import { apiGet, apiPost } from '../../api/client.ts'

export type CategoryType = 'expense' | 'income'

export type Category = {
  id: number
  name: string
  /** The id of a drawing in `category-icons.svg`. */
  icon: string
  /** The name of a colour, such as `orange`. */
  color: string
  type: CategoryType
}

export type CategoryCreate = Omit<Category, 'id'>

/** Expenses first, each type in the order the users chose. */
export function getCategories(spaceId: number): Promise<Category[]> {
  return apiGet<Category[]>(`/spaces/${spaceId}/categories`)
}

export function createCategory(spaceId: number, data: CategoryCreate): Promise<Category> {
  return apiPost<Category>(`/spaces/${spaceId}/categories`, data)
}
