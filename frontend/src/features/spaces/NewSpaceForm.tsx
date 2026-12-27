import { useState } from 'react'
import type { FormEvent } from 'react'
import { getMessage } from '../../api/client.ts'
import CurrencySelect from '../../components/CurrencySelect.tsx'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import { createSpace } from './api.ts'
import type { Currency, Space } from './api.ts'
import styles from './SpaceMenu.module.css'

type NewSpaceFormProps = {
  onCreated: (space: Space) => void
}

function NewSpaceForm({ onCreated }: NewSpaceFormProps) {
  const [name, setName] = useState('')
  const [currency, setCurrency] = useState<Currency | null>(null)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (currency === null) return
    setSending(true)
    setError(null)
    try {
      onCreated(await createSpace({ name, main_currency: currency }))
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <TextField
        label="Space name"
        autoFocus
        required
        maxLength={100}
        value={name}
        onChange={(event) => setName(event.target.value)}
      />
      <CurrencySelect label="Main currency" value={currency} onChange={setCurrency} />
      {error !== null && <ErrorMessage message={error} />}
      <button className={formStyles.submit} type="submit" disabled={sending}>
        {sending ? 'Creating…' : 'Create space'}
      </button>
    </form>
  )
}

export default NewSpaceForm
