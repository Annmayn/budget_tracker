import { useEffect, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import { getHealth } from './api.ts'
import type { Health } from './api.ts'

function HealthStatus() {
  const [health, setHealth] = useState<Health | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false

    getHealth().then(
      (result) => {
        if (!ignore) setHealth(result)
      },
      (reason: unknown) => {
        if (!ignore) setError(getMessage(reason))
      },
    )

    return () => {
      ignore = true
    }
  }, [])

  if (error !== null) return <p role="alert">{error}</p>
  if (health === null) return <p>Checking…</p>

  return (
    <ul>
      <li>API: {health.status}</li>
      <li>Database: {health.database}</li>
    </ul>
  )
}

export default HealthStatus
