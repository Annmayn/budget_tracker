import { apiGet, apiPost } from '../../api/client.ts'

export type Currency = 'USD' | 'EUR' | 'NPR' | 'CAD' | 'INR' | 'KRW'

export type Space = {
  id: number
  name: string
  main_currency: Currency
  /** When it was archived, or null while it is in use. */
  archived_at: string | null
}

export type SpaceCreate = {
  name: string
  main_currency: Currency
}

export function getSpaces(): Promise<Space[]> {
  return apiGet<Space[]>('/spaces')
}

export function createSpace(data: SpaceCreate): Promise<Space> {
  return apiPost<Space>('/spaces', data)
}

export function archiveSpace(spaceId: number): Promise<Space> {
  return apiPost<Space>(`/spaces/${spaceId}/archive`)
}

export function restoreSpace(spaceId: number): Promise<Space> {
  return apiPost<Space>(`/spaces/${spaceId}/restore`)
}
