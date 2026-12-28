import CategoryIcon from '../../components/CategoryIcon.tsx'
import { formatAmount } from '../../money.ts'
import type { Category } from '../categories/api.ts'
import type { Transaction } from './api.ts'
import { formatDay } from './dates.ts'
import styles from './TransactionList.module.css'

type TransactionRowProps = {
  transaction: Transaction
  category: Category
  /** Whether it takes the focus when it appears. */
  autoFocus: boolean
  onOpen: () => void
}

function TransactionRow({ transaction, category, autoFocus, onOpen }: TransactionRowProps) {
  return (
    <button className={styles.row} type="button" autoFocus={autoFocus} onClick={onOpen}>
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
  )
}

export default TransactionRow
