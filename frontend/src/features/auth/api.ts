import { apiPost } from '../../api/client.ts'

export type User = {
  id: number
  name: string
  email: string
}

export type SessionCreate = {
  email: string
  password: string
}

export function logIn(data: SessionCreate): Promise<User> {
  return apiPost<User>('/sessions', data)
}
