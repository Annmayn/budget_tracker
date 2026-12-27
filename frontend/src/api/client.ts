const API_PREFIX = '/api/v1'

async function getErrorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    if (
      typeof body === 'object' &&
      body !== null &&
      'detail' in body &&
      typeof body.detail === 'string'
    ) {
      return body.detail
    }
  } catch {
    // Not JSON, such as the Vite proxy's response when the API is not running.
  }
  return `Request failed (status ${response.status})`
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${API_PREFIX}${path}`)
  if (!response.ok) {
    throw new Error(await getErrorMessage(response))
  }
  return response.json()
}
