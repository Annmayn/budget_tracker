import { useState } from 'react'
import type { FormEvent } from 'react'
import { getMessage } from '../../api/client.ts'
import CurrencySelect from '../../components/CurrencySelect.tsx'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import type { Currency } from '../spaces/api.ts'
import { signUp } from './api.ts'
import type { UserCreate } from './api.ts'
import AuthLayout from './AuthLayout.tsx'
import styles from './AuthLayout.module.css'

// The currency starts empty, so that it is a choice and not a default.
type SignUpForm = Omit<UserCreate, 'main_currency'> & {
  main_currency: Currency | null
}

const EMPTY_FORM: SignUpForm = {
  name: '',
  email: '',
  password: '',
  space_name: '',
  main_currency: null,
}

type SignUpScreenProps = {
  onLoggedIn: () => void
  onLogInInstead: () => void
}

function SignUpScreen({ onLoggedIn, onLogInInstead }: SignUpScreenProps) {
  const [form, setForm] = useState(EMPTY_FORM)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function update(changes: Partial<SignUpForm>) {
    setForm((current) => ({ ...current, ...changes }))
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (form.main_currency === null) return
    setSending(true)
    setError(null)
    try {
      await signUp({ ...form, main_currency: form.main_currency })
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
          value={form.name}
          onChange={(event) => update({ name: event.target.value })}
        />
        <TextField
          label="Email"
          type="email"
          autoComplete="email"
          required
          maxLength={254}
          value={form.email}
          onChange={(event) => update({ email: event.target.value })}
        />
        <TextField
          label="Password"
          type="password"
          autoComplete="new-password"
          required
          minLength={8}
          maxLength={128}
          hint="At least 8 characters."
          value={form.password}
          onChange={(event) => update({ password: event.target.value })}
        />
        <div className={styles.firstSpace}>
          <TextField
            label="Name your first space"
            required
            maxLength={100}
            hint="A space keeps one set of spending together."
            value={form.space_name}
            onChange={(event) => update({ space_name: event.target.value })}
          />
        </div>
        <CurrencySelect
          label="Main currency"
          value={form.main_currency}
          onChange={(currency) => update({ main_currency: currency })}
        />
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
