/** Today on this device, as `YYYY-MM-DD`. */
export function getToday(): string {
  const now = new Date()
  // `toISOString` alone would give the day in UTC, which can be yesterday or tomorrow here.
  const midnight = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())
  return new Date(midnight).toISOString().slice(0, 10)
}

// A day has no timezone, so it is read and written in UTC everywhere.
function toDate(day: string): Date {
  return new Date(`${day}T00:00:00Z`)
}

export function moveDay(day: string, days: number): string {
  const date = toDate(day)
  date.setUTCDate(date.getUTCDate() + days)
  return date.toISOString().slice(0, 10)
}

/** Such as `Today, 28 December`, `Sat, 26 December` or `Wed, 31 December 2025`. */
export function formatDay(day: string): string {
  const today = getToday()
  const format = (options: Intl.DateTimeFormatOptions) =>
    toDate(day).toLocaleDateString('en-GB', { timeZone: 'UTC', ...options })
  const isThisYear = day.slice(0, 4) === today.slice(0, 4)
  const date = format({ day: 'numeric', month: 'long', year: isThisYear ? undefined : 'numeric' })
  if (day === today) return `Today, ${date}`
  if (day === moveDay(today, -1)) return `Yesterday, ${date}`
  return `${format({ weekday: 'short' })}, ${date}`
}
