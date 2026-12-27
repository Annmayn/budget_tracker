import { apiGet } from '../../api/client.ts'

export type Health = {
  status: 'ok'
  database: 'ok'
}

export function getHealth(): Promise<Health> {
  return apiGet<Health>('/health')
}
