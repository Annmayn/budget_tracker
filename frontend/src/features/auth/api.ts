import { apiDelete, apiPost } from '../../api/client.ts'
import type { Currency } from '../spaces/api.ts'

export type User = {
  id: number
  name: string
  email: string
}

export type UserCreate = {
  name: string
  email: string
  password: string
  space_name: string
  main_currency: Currency
}

export type SessionCreate = {
  email: string
  password: string
}

export function logIn(data: SessionCreate): Promise<User> {
  return apiPost<User>('/sessions', data)
}

export function signUp(data: UserCreate): Promise<User> {
  return apiPost<User>('/users', data)
}

export function logOut(): Promise<void> {
  return apiDelete('/sessions/current')
}
