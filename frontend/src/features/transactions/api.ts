import { apiGet, apiPost } from '../../api/client.ts'
import type { Currency } from '../spaces/api.ts'

export type Transaction = {
  id: number
  category_id: number
  /** A decimal string, such as `10.50`. */
  amount: string
  currency: Currency
  /** `YYYY-MM-DD` */
  date: string
  note: string | null
}

/** Has no currency: it is always the space's main one. */
export type TransactionCreate = Omit<Transaction, 'id' | 'currency'>

/** Takes the month as `YYYY-MM`. Newest first. */
export function getTransactions(spaceId: number, month: string): Promise<Transaction[]> {
  return apiGet<Transaction[]>(`/spaces/${spaceId}/transactions?month=${month}`)
}

export function createTransaction(
  spaceId: number,
  data: TransactionCreate,
): Promise<Transaction> {
  return apiPost<Transaction>(`/spaces/${spaceId}/transactions`, data)
}
