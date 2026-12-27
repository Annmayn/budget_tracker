const KEY = 'last_space_id'

// Storage can be blocked by the browser. The app then opens the first space.

export function readLastSpaceId(): number | null {
  try {
    const value = localStorage.getItem(KEY)
    return value === null ? null : Number(value)
  } catch {
    return null
  }
}

export function saveLastSpaceId(spaceId: number): void {
  try {
    localStorage.setItem(KEY, String(spaceId))
  } catch {
    // Nothing to do.
  }
}
