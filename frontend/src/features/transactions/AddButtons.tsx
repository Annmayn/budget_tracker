import Icon from '../../components/Icon.tsx'
import type { CategoryType } from '../categories/api.ts'
import styles from './AddButtons.module.css'

type AddButtonsProps = {
  /** The button with this type takes the focus. */
  focusType: CategoryType | null
  onAdd: (type: CategoryType) => void
}

function AddButtons({ focusType, onAdd }: AddButtonsProps) {
  return (
    <nav className={styles.bar} aria-label="Add a transaction">
      <button
        className={styles.button}
        type="button"
        aria-label="Add expense"
        autoFocus={focusType === 'expense'}
        onClick={() => onAdd('expense')}
      >
        <span className={styles.expense}>
          <Icon name="minus-thick" size={42} />
        </span>
        Expense
      </button>
      <button
        className={styles.button}
        type="button"
        aria-label="Add income"
        autoFocus={focusType === 'income'}
        onClick={() => onAdd('income')}
      >
        <span className={styles.income}>
          <Icon name="plus-thick" size={42} />
        </span>
        Income
      </button>
    </nav>
  )
}

export default AddButtons
