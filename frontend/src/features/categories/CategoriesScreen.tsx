import { useEffect, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import formStyles from '../../components/form.module.css'
import { getCategories } from './api.ts'
import type { Category, CategoryType } from './api.ts'
import styles from './CategoriesScreen.module.css'
import CategoryForm from './CategoryForm.tsx'
import CategoryIcon from './CategoryIcon.tsx'
import ScreenHeader from './ScreenHeader.tsx'

const SECTIONS: { type: CategoryType; title: string }[] = [
  { type: 'expense', title: 'Expenses' },
  { type: 'income', title: 'Income' },
]

type LoadState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'ready'; categories: Category[] }

type CategoriesScreenProps = {
  spaceId: number
  onBack: () => void
}

function CategoriesScreen({ spaceId, onBack }: CategoriesScreenProps) {
  const [state, setState] = useState<LoadState>({ status: 'loading' })
  // Counts the tries, so that "Try again" loads once more.
  const [attempt, setAttempt] = useState(1)
  const [adding, setAdding] = useState(false)
  // The button that opened the form takes the focus again after coming back.
  const [cameBack, setCameBack] = useState(false)

  useEffect(() => {
    let ignore = false
    getCategories(spaceId).then(
      (categories) => {
        if (!ignore) setState({ status: 'ready', categories })
      },
      (reason: unknown) => {
        if (!ignore) setState({ status: 'error', message: getMessage(reason) })
      },
    )
    return () => {
      ignore = true
    }
  }, [spaceId, attempt])

  function retry() {
    setState({ status: 'loading' })
    setAttempt(attempt + 1)
  }

  function handleSaved(category: Category) {
    setState((current) =>
      current.status === 'ready'
        ? { status: 'ready', categories: [...current.categories, category] }
        : current,
    )
  }

  if (adding) {
    return (
      <CategoryForm
        spaceId={spaceId}
        onSaved={handleSaved}
        onBack={() => {
          setAdding(false)
          setCameBack(true)
        }}
      />
    )
  }

  return (
    <>
      <ScreenHeader title="Categories" onBack={onBack} />
      <main className={styles.content}>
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
          <p className={styles.note}>This space has no categories yet.</p>
        )}
        {state.status === 'ready' &&
          SECTIONS.map(({ type, title }) => {
            const categories = state.categories.filter((category) => category.type === type)
            if (categories.length === 0) return null
            return (
              <section key={type}>
                <h2 className={styles.sectionTitle}>{title}</h2>
                <ul className={styles.grid}>
                  {categories.map((category) => (
                    <li className={styles.tile} key={category.id}>
                      <span className={styles.circle}>
                        <CategoryIcon name={category.icon} />
                      </span>
                      <span className={styles.name}>{category.name}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )
          })}
      </main>
      {state.status === 'ready' && (
        <div className={styles.footer}>
          <button
            className={styles.add}
            type="button"
            autoFocus={cameBack}
            onClick={() => setAdding(true)}
          >
            <Icon name="plus" />
            New category
          </button>
        </div>
      )}
    </>
  )
}

export default CategoriesScreen
