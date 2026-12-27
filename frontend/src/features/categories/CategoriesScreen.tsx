import { useEffect, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import formStyles from '../../components/form.module.css'
import { getCategories, reorderCategories } from './api.ts'
import type { Category, CategoryType } from './api.ts'
import styles from './CategoriesScreen.module.css'
import CategoryForm from './CategoryForm.tsx'
import CategoryIcon from './CategoryIcon.tsx'
import MoveButtons from './MoveButtons.tsx'
import { moveTo, sortByIds } from './order.ts'
import ScreenHeader from './ScreenHeader.tsx'

const SECTIONS: { type: CategoryType; title: string }[] = [
  { type: 'expense', title: 'Expenses' },
  { type: 'income', title: 'Income' },
]

/** Each list is in the order the users chose. */
type CategoriesByType = Record<CategoryType, Category[]>

type LoadState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'ready'; categories: CategoriesByType }

/** The form is open, for this category or for a new one. */
type OpenForm = { category: Category | null }

/** The move of this category could not be saved. */
type OrderError = { categoryId: number; message: string }

function groupByType(categories: Category[]): CategoriesByType {
  return {
    expense: categories.filter((category) => category.type === 'expense'),
    income: categories.filter((category) => category.type === 'income'),
  }
}

type CategoriesScreenProps = {
  spaceId: number
  onBack: () => void
}

function CategoriesScreen({ spaceId, onBack }: CategoriesScreenProps) {
  const [state, setState] = useState<LoadState>({ status: 'loading' })
  // Counts the tries, so that "Try again" loads once more.
  const [attempt, setAttempt] = useState(1)
  const [form, setForm] = useState<OpenForm | null>(null)
  // The form that was open last. The button that opened it takes the focus again.
  const [closedForm, setClosedForm] = useState<OpenForm | null>(null)
  const [savingOrder, setSavingOrder] = useState(false)
  const [orderError, setOrderError] = useState<OrderError | null>(null)

  useEffect(() => {
    let ignore = false
    getCategories(spaceId).then(
      (categories) => {
        if (!ignore) setState({ status: 'ready', categories: groupByType(categories) })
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

  function getIds(type: CategoryType): number[] {
    if (state.status !== 'ready') return []
    return state.categories[type].map((category) => category.id)
  }

  function changeList(type: CategoryType, change: (list: Category[]) => Category[]) {
    setState((current) => {
      if (current.status !== 'ready') return current
      const { categories } = current
      return { status: 'ready', categories: { ...categories, [type]: change(categories[type]) } }
    })
  }

  /** Shows the new order at once, and the old one again if it cannot be saved. */
  async function saveOrder(type: CategoryType, movedId: number, ids: number[]) {
    const oldIds = getIds(type)
    changeList(type, (list) => sortByIds(list, ids))
    setSavingOrder(true)
    setOrderError(null)
    try {
      await reorderCategories(spaceId, type, ids)
    } catch (reason) {
      changeList(type, (list) => sortByIds(list, oldIds))
      setOrderError({ categoryId: movedId, message: getMessage(reason) })
    }
    setSavingOrder(false)
  }

  function openForm(category: Category | null) {
    setForm({ category })
    setOrderError(null)
  }

  function handleSaved(saved: Category) {
    // Opened again before it was saved: with the old values, saving again would undo it.
    setForm((current) => (current?.category?.id === saved.id ? { category: saved } : current))
    changeList(saved.type, (list) =>
      list.some((category) => category.id === saved.id)
        ? list.map((category) => (category.id === saved.id ? saved : category))
        : [...list, saved],
    )
  }

  if (form !== null) {
    const { category } = form
    const ids = category === null ? [] : getIds(category.type)
    return (
      <CategoryForm
        // Starts again with the saved values, if they arrive while the form is open.
        key={JSON.stringify(category)}
        spaceId={spaceId}
        category={category}
        onSaved={handleSaved}
        onBack={() => {
          setForm(null)
          setClosedForm(form)
          // Already read in this form. The list shows the error of any other category.
          if (orderError?.categoryId === category?.id) setOrderError(null)
        }}
      >
        {category !== null && (
          <MoveButtons
            index={ids.indexOf(category.id)}
            count={ids.length}
            saving={savingOrder}
            error={orderError?.categoryId === category.id ? orderError.message : null}
            onMove={(index) =>
              saveOrder(category.type, category.id, moveTo(ids, category.id, index))
            }
          />
        )}
      </CategoryForm>
    )
  }

  const isEmpty =
    state.status === 'ready' && SECTIONS.every(({ type }) => state.categories[type].length === 0)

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
        {isEmpty && <p className={styles.note}>This space has no categories yet.</p>}
        {state.status === 'ready' &&
          SECTIONS.map(({ type, title }) => {
            const categories = state.categories[type]
            if (categories.length === 0) return null
            return (
              <section key={type}>
                <h2 className={styles.sectionTitle}>{title}</h2>
                <ul className={styles.grid}>
                  {categories.map((category) => (
                    <li key={category.id}>
                      <button
                        className={styles.tile}
                        type="button"
                        aria-label={`Edit ${category.name}`}
                        autoFocus={closedForm?.category?.id === category.id}
                        onClick={() => openForm(category)}
                      >
                        <span className={styles.circle}>
                          <CategoryIcon name={category.icon} />
                        </span>
                        <span className={styles.name}>{category.name}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            )
          })}
      </main>
      {state.status === 'ready' && (
        <div className={styles.footer}>
          {orderError !== null && <ErrorMessage message={orderError.message} />}
          <button
            className={styles.add}
            type="button"
            autoFocus={closedForm !== null && closedForm.category === null}
            onClick={() => openForm(null)}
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
