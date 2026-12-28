import Icon from '../../components/Icon.tsx'
import styles from './TransactionForm.module.css'

const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '0', 'delete']

const LABELS: Record<string, string> = { '.': 'Decimal point', delete: 'Delete last digit' }

type KeypadProps = {
  onPress: (key: string) => void
}

function Keypad({ onPress }: KeypadProps) {
  return (
    <div className={styles.keypad} role="group" aria-label="Amount keypad">
      {KEYS.map((key) => (
        <button
          className={styles.key}
          type="button"
          key={key}
          aria-label={LABELS[key]}
          onClick={() => onPress(key)}
        >
          {key === 'delete' ? <Icon name="delete" size={25} /> : key}
        </button>
      ))}
    </div>
  )
}

export default Keypad
