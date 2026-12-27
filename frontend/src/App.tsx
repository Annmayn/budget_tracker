import { useEffect, useState } from 'react'
import styles from './App.module.css'
import { ApiError, getMessage } from './api/client.ts'
import ErrorMessage from './components/ErrorMessage.tsx'
import formStyles from './components/form.module.css'
import AuthScreens from './features/auth/AuthScreens.tsx'
import HealthStatus from './features/health/HealthStatus.tsx'
import { getSpaces } from './features/spaces/api.ts'
import type { Space } from './features/spaces/api.ts'

type AppState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'logged-out' }
  | { status: 'ready'; spaces: Space[] }

async function loadState(): Promise<AppState> {
  try {
    return { status: 'ready', spaces: await getSpaces() }
  } catch (reason) {
    if (reason instanceof ApiError && reason.status === 401) return { status: 'logged-out' }
    return { status: 'error', message: getMessage(reason) }
  }
}

function App() {
  const [state, setState] = useState<AppState>({ status: 'loading' })

  useEffect(() => {
    let ignore = false
    loadState().then((loaded) => {
      if (!ignore) setState(loaded)
    })
    return () => {
      ignore = true
    }
  }, [])

  async function reload() {
    setState({ status: 'loading' })
    setState(await loadState())
  }

  if (state.status === 'loading') {
    return (
      <p className={styles.status} role="status">
        Loading…
      </p>
    )
  }
  if (state.status === 'logged-out') return <AuthScreens onLoggedIn={reload} />
  if (state.status === 'error') {
    return (
      <main className={styles.status}>
        <ErrorMessage message={state.message} />
        <button className={formStyles.submit} type="button" onClick={reload}>
          Try again
        </button>
      </main>
    )
  }

  const openSpace = state.spaces.find((space) => space.archived_at === null)

  return (
    <main>
      <h1>{openSpace?.name ?? 'No space is open'}</h1>
      <HealthStatus />
    </main>
  )
}

export default App
