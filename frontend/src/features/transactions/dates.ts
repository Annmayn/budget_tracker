/** Today on this device, as `YYYY-MM-DD`. */
export function getToday(): string {
  const now = new Date()
  // `toISOString` alone would give the day in UTC, which can be yesterday or tomorrow here.
  const midnight = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())
  return new Date(midnight).toISOString().slice(0, 10)
}
