const API_PREFIX = '/api/v1'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/** What to show for anything that was thrown. */
export function getMessage(reason: unknown): string {
  if (reason instanceof ApiError) return reason.message
  // `fetch` itself failed, and its own message differs per browser.
  return 'Something went wrong. Check your connection and try again.'
}

/** The name of the field in a validation error, such as `main currency`. */
function getInvalidField(detail: unknown): string | null {
  if (!Array.isArray(detail)) return null
  const first: unknown = detail[0]
  if (typeof first !== 'object' || first === null || !('loc' in first)) return null
  const field: unknown = Array.isArray(first.loc) ? first.loc.at(-1) : null
  return typeof field === 'string' ? field.replaceAll('_', ' ') : null
}

async function getErrorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      if (typeof body.detail === 'string') return body.detail
      const field = getInvalidField(body.detail)
      if (field !== null) return `Check the ${field} and try again`
    }
  } catch {
    // Not JSON, such as the Vite proxy's response when the API is not running.
  }
  return `Request failed (status ${response.status})`
}

async function send(method: string, path: string, body?: unknown): Promise<Response> {
  const response = await fetch(`${API_PREFIX}${path}`, {
    method,
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (!response.ok) {
    throw new ApiError(response.status, await getErrorMessage(response))
  }
  return response
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await send('GET', path)
  return response.json()
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const response = await send('POST', path, body)
  return response.json()
}

export async function apiPatch<T>(path: string, body: unknown): Promise<T> {
  const response = await send('PATCH', path, body)
  return response.json()
}

export async function apiDelete(path: string): Promise<void> {
  await send('DELETE', path)
}
