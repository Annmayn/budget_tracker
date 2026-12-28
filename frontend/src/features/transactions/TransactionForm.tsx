import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import formStyles from '../../components/form.module.css'
import { formatTypedAmount } from '../../money.ts'
import { getCategories } from '../categories/api.ts'
import type { Category, CategoryType } from '../categories/api.ts'
import type { Space } from '../spaces/api.ts'
import { isAboveZero, pressKey, toAmount } from './amount.ts'
import { createTransaction } from './api.ts'
import CategoryPicker from './CategoryPicker.tsx'
import DateField from './DateField.tsx'
import { getToday } from './dates.ts'
import Keypad from './Keypad.tsx'
import styles from './TransactionForm.module.css'

type LoadState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'ready'; categories: Category[] }

type TransactionFormProps = {
  space: Space
  type: CategoryType
  onSaved: () => void
  onClose: () => void
}

function TransactionForm({ space, type, onSaved, onClose }: TransactionFormProps) {
  const [state, setState] = useState<LoadState>({ status: 'loading' })
  // Counts the tries, so that "Try again" loads once more.
  const [attempt, setAttempt] = useState(1)
  const formRef = useRef<HTMLFormElement>(null)
  // As typed on the keypad, such as `1234.5`.
  const [amount, setAmount] = useState('0')
  const [date, setDate] = useState(getToday)
  const [note, setNote] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [categoryId, setCategoryId] = useState<number | null>(null)

  // The page keeps its scroll position when one screen replaces another.
  useLayoutEffect(() => {
    window.scrollTo(0, 0)
  }, [])

  useEffect(() => {
    let ignore = false
    getCategories(space.id).then(
      (all) => {
        const categories = all.filter((category) => category.type === type)
        if (!ignore) setState({ status: 'ready', categories })
      },
      (reason: unknown) => {
        if (!ignore) setState({ status: 'error', message: getMessage(reason) })
      },
    )
    return () => {
      ignore = true
    }
  }, [space.id, type, attempt])

  function retry() {
    setState({ status: 'loading' })
    setAttempt(attempt + 1)
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (categoryId === null) return
    setSending(true)
    setError(null)
    try {
      await createTransaction(space.id, {
        category_id: categoryId,
        amount: toAmount(amount),
        date,
        note: note.trim() === '' ? null : note,
      })
      onSaved()
      // Already left while it was being saved: do not close what is open now.
      if (formRef.current !== null) onClose()
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  const shownAmount = formatTypedAmount(amount)

  return (
    <form className={styles.screen} ref={formRef} onSubmit={handleSubmit}>
      <header className={styles.header}>
        <div className={styles.bar}>
          {/* Takes the focus, because the control that opened this screen is gone. */}
          <button
            className={styles.iconButton}
            type="button"
            aria-label="Close"
            autoFocus
            onClick={onClose}
          >
            <Icon name="close" size={25} />
          </button>
          <h1 className={styles.title}>{type === 'expense' ? 'Add expense' : 'Add income'}</h1>
        </div>
        <div className={styles.total}>
          <span className={styles.currency}>{space.main_currency}</span>
          <output
            className={shownAmount.length > 9 ? styles.longAmount : styles.amount}
            aria-label="Amount"
          >
            {shownAmount}
          </output>
        </div>
      </header>
      <main className={styles.content}>
        <section className={styles.categories} aria-label="Categories">
          {state.status === 'loading' && (
            <p className={styles.message} role="status">
              Loading…
            </p>
          )}
          {state.status === 'error' && (
            <div className={styles.failed}>
              <ErrorMessage message={state.message} />
              <button className={formStyles.submit} type="button" onClick={retry}>
                Try again
              </button>
            </div>
          )}
          {state.status === 'ready' && state.categories.length === 0 && (
            <p className={styles.message}>
              This space has no {type} categories yet. Add one under Categories in the space menu.
            </p>
          )}
          {state.status === 'ready' && (
            <CategoryPicker
              categories={state.categories}
              value={categoryId}
              onChange={setCategoryId}
            />
          )}
        </section>
        <DateField value={date} onChange={setDate} />
        <label className={styles.note}>
          <Icon name="pencil" size={19} />
          <input
            className={styles.noteInput}
            aria-label="Note"
            placeholder="Add a note"
            maxLength={500}
            value={note}
            onChange={(event) => setNote(event.target.value)}
          />
        </label>
        <Keypad onPress={(key) => setAmount((current) => pressKey(current, key))} />
        {error !== null && <ErrorMessage message={error} />}
        <button
          className={formStyles.submit}
          type="submit"
          disabled={sending || categoryId === null || !isAboveZero(amount)}
        >
          {sending ? 'Saving…' : `Save ${type}`}
        </button>
      </main>
    </form>
  )
}

export default TransactionForm
