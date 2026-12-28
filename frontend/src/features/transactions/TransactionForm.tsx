import { useLayoutEffect } from 'react'
import Icon from '../../components/Icon.tsx'
import type { CategoryType } from '../categories/api.ts'
import styles from './TransactionForm.module.css'

type TransactionFormProps = {
  type: CategoryType
  onClose: () => void
}

function TransactionForm({ type, onClose }: TransactionFormProps) {
  // The page keeps its scroll position when one screen replaces another.
  useLayoutEffect(() => {
    window.scrollTo(0, 0)
  }, [])

  return (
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
  )
}

export default TransactionForm
