import { useEffect, useLayoutEffect, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import formStyles from '../../components/form.module.css'
import { getCategories } from '../categories/api.ts'
import type { Category, CategoryType } from '../categories/api.ts'
import CategoryPicker from './CategoryPicker.tsx'
import styles from './TransactionForm.module.css'

type LoadState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'ready'; categories: Category[] }

type TransactionFormProps = {
  spaceId: number
  type: CategoryType
  onClose: () => void
}

function TransactionForm({ spaceId, type, onClose }: TransactionFormProps) {
  const [state, setState] = useState<LoadState>({ status: 'loading' })
  // Counts the tries, so that "Try again" loads once more.
  const [attempt, setAttempt] = useState(1)
  const [categoryId, setCategoryId] = useState<number | null>(null)

  // The page keeps its scroll position when one screen replaces another.
  useLayoutEffect(() => {
    window.scrollTo(0, 0)
  }, [])

  useEffect(() => {
    let ignore = false
    getCategories(spaceId).then(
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
  }, [spaceId, type, attempt])

  function retry() {
    setState({ status: 'loading' })
    setAttempt(attempt + 1)
  }

  return (
    <div className={styles.screen}>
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
      </header>
      <main className={styles.content}>
        <section className={styles.categories} aria-label="Categories">
          {state.status === 'loading' && (
            <p className={styles.note} role="status">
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
            <p className={styles.note}>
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
      </main>
    </div>
  )
}

export default TransactionForm
