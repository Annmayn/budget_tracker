import { useEffect, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import CategoryIcon from '../../components/CategoryIcon.tsx'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import formStyles from '../../components/form.module.css'
import { formatAmount } from '../../money.ts'
import { getCategories } from '../categories/api.ts'
import type { Category, CategoryType } from '../categories/api.ts'
import { getTransactions } from './api.ts'
import type { Transaction } from './api.ts'
import { formatDay, getToday } from './dates.ts'
import styles from './TransactionList.module.css'

type Row = { transaction: Transaction; category: Category }

type LoadState =
  | { status: 'loading' }
  | { status: 'error'; message: string }
  | { status: 'ready'; rows: Row[] }

async function loadRows(spaceId: number): Promise<Row[]> {
  const month = getToday().slice(0, 7)
  const [transactions, categories] = await Promise.all([
    getTransactions(spaceId, month),
    getCategories(spaceId),
  ])
  const categoriesById = new Map(categories.map((category) => [category.id, category]))
  return transactions.flatMap((transaction) => {
    const category = categoriesById.get(transaction.category_id)
    // Only if it was added elsewhere between the two requests. The next load has it.
    return category === undefined ? [] : [{ transaction, category }]
  })
}

type TransactionListProps = {
  spaceId: number
  /** The transaction that was open last. */
  focusId: number | undefined
  onOpen: (transaction: Transaction, type: CategoryType) => void
}

/** This month's transactions, newest first. */
function TransactionList({ spaceId, focusId, onOpen }: TransactionListProps) {
  const [state, setState] = useState<LoadState>({ status: 'loading' })
  // Counts the tries, so that "Try again" loads once more.
  const [attempt, setAttempt] = useState(1)

  useEffect(() => {
    let ignore = false
    loadRows(spaceId).then(
      (rows) => {
        if (!ignore) setState({ status: 'ready', rows })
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

  if (state.status === 'loading') {
    return (
      <p className={styles.message} role="status">
        Loading…
      </p>
    )
  }
  if (state.status === 'error') {
    return (
      <div className={styles.failed}>
        <ErrorMessage message={state.message} />
        <button className={formStyles.submit} type="button" onClick={retry}>
          Try again
        </button>
      </div>
    )
  }
  if (state.rows.length === 0) {
    return <p className={styles.message}>Nothing here yet this month.</p>
  }

  return (
    <>
      <h1 className={styles.title}>This month</h1>
      <ul className={styles.list}>
        {state.rows.map(({ transaction, category }) => (
          <li key={transaction.id}>
            <button
              className={styles.row}
              type="button"
              autoFocus={transaction.id === focusId}
              onClick={() => onOpen(transaction, category.type)}
            >
              <span className={styles.circle}>
                <CategoryIcon name={category.icon} size={22} />
              </span>
              <span className={styles.text}>
                <span className={styles.name}>{transaction.note ?? category.name}</span>
                <span className={styles.detail}>
                  {category.name} · {formatDay(transaction.date)}
                </span>
              </span>
              <span className={styles[category.type]}>
                {category.type === 'expense' ? '−' : '+'}
                {formatAmount(transaction.amount)}{' '}
                <span className={styles.currency}>{transaction.currency}</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
    </>
  )
}

export default TransactionList
