const MAX_WHOLE_DIGITS = 9
const MAX_DECIMALS = 2

/** The typed amount after pressing a key: a digit, `.` or `delete`. */
export function pressKey(typed: string, key: string): string {
  if (key === 'delete') return typed.length > 1 ? typed.slice(0, -1) : '0'
  const [whole, fraction] = typed.split('.')
  if (key === '.') return fraction === undefined ? `${typed}.` : typed
  const isFull =
    fraction === undefined ? whole.length >= MAX_WHOLE_DIGITS : fraction.length >= MAX_DECIMALS
  if (isFull) return typed
  return typed === '0' ? key : typed + key
}

export function isAboveZero(typed: string): boolean {
  return /[1-9]/.test(typed)
}

/** The typed amount as the API takes it, without a point at the end. */
export function toAmount(typed: string): string {
  return typed.endsWith('.') ? typed.slice(0, -1) : typed
}
