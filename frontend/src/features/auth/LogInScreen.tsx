import { useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError, getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import { logIn } from './api.ts'
import AuthLayout from './AuthLayout.tsx'
import styles from './AuthLayout.module.css'

type LogInScreenProps = {
  onLoggedIn: () => void
  onSignUpInstead: () => void
}

function LogInScreen({ onLoggedIn, onSignUpInstead }: LogInScreenProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setSending(true)
    setError(null)
    try {
      await logIn({ email, password })
      onLoggedIn()
    } catch (reason) {
      const wrong = reason instanceof ApiError && reason.status === 401
      setError(wrong ? 'Email or password is wrong.' : getMessage(reason))
      setSending(false)
    }
  }

  return (
    <AuthLayout title="Welcome back" size="tall">
      <form className={styles.form} onSubmit={handleSubmit}>
        {error !== null && <ErrorMessage message={error} />}
        <TextField
          label="Email"
          type="email"
          autoComplete="email"
          required
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <TextField
          label="Password"
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
        <button className={formStyles.submit} type="submit" disabled={sending}>
          {sending ? 'Logging in…' : 'Log in'}
        </button>
      </form>
      <p className={styles.otherScreen}>
        New here?{' '}
        <button
          className={styles.link}
          type="button"
          disabled={sending}
          onClick={onSignUpInstead}
        >
          Create an account
        </button>
      </p>
    </AuthLayout>
  )
}

export default LogInScreen
