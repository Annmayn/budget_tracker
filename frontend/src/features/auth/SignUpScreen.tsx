import { useState } from 'react'
import type { FormEvent } from 'react'
import { getMessage } from '../../api/client.ts'
import CurrencySelect from '../../components/CurrencySelect.tsx'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import type { Currency } from '../spaces/api.ts'
import { signUp } from './api.ts'
import AuthLayout from './AuthLayout.tsx'
import styles from './AuthLayout.module.css'

type SignUpScreenProps = {
  onLoggedIn: () => void
  onLogInInstead: () => void
}

function SignUpScreen({ onLoggedIn, onLogInInstead }: SignUpScreenProps) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [spaceName, setSpaceName] = useState('')
  const [currency, setCurrency] = useState<Currency | null>(null)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (currency === null) return
    setSending(true)
    setError(null)
    try {
      await signUp({
        name,
        email,
        password,
        space_name: spaceName,
        main_currency: currency,
      })
      onLoggedIn()
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  return (
    <AuthLayout title="Create your account" size="short">
      <form className={styles.form} onSubmit={handleSubmit}>
        <TextField
          label="Your name"
          autoComplete="name"
          required
          maxLength={100}
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
        <TextField
          label="Email"
          type="email"
          autoComplete="email"
          required
          maxLength={254}
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <TextField
          label="Password"
          type="password"
          autoComplete="new-password"
          required
          minLength={8}
          maxLength={128}
          hint="At least 8 characters."
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
        <div className={styles.firstSpace}>
          <TextField
            label="Name your first space"
            required
            maxLength={100}
            hint="A space keeps one set of spending together."
            value={spaceName}
            onChange={(event) => setSpaceName(event.target.value)}
          />
        </div>
        <CurrencySelect label="Main currency" value={currency} onChange={setCurrency} />
        {error !== null && <ErrorMessage message={error} />}
        <button className={formStyles.submit} type="submit" disabled={sending}>
          {sending ? 'Creating account…' : 'Create account'}
        </button>
      </form>
      <p className={styles.otherScreen}>
        Have an account?{' '}
        <button
          className={styles.link}
          type="button"
          disabled={sending}
          onClick={onLogInInstead}
        >
          Log in
        </button>
      </p>
    </AuthLayout>
  )
}

export default SignUpScreen
