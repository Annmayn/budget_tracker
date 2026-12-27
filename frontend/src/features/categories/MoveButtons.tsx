import ErrorMessage from '../../components/ErrorMessage.tsx'
import styles from './CategoryForm.module.css'

type MoveButtonsProps = {
  /** The place in the list, counted from 0. */
  index: number
  count: number
  saving: boolean
  error: string | null
  onMove: (newIndex: number) => void
}

/** Changes the order for people who can't hold and drag. */
function MoveButtons({ index, count, saving, error, onMove }: MoveButtonsProps) {
  const steps = [
    { label: 'Move earlier', newIndex: index - 1, possible: index > 0 },
    { label: 'Move later', newIndex: index + 1, possible: index < count - 1 },
  ]

  return (
    <fieldset className={styles.field}>
      <legend className={styles.legend}>Place in the list</legend>
      <p className={styles.place} role="status">
        {index + 1} of {count}
      </p>
      <div className={styles.moves}>
        {steps.map(({ label, newIndex, possible }) => (
          // Not `disabled`, which would take the focus away in the middle of moving.
          <button
            className={styles.move}
            type="button"
            key={label}
            aria-disabled={saving || !possible}
            onClick={() => {
              if (!saving && possible) onMove(newIndex)
            }}
          >
            {label}
          </button>
        ))}
      </div>
      {error !== null && <ErrorMessage message={error} />}
    </fieldset>
  )
}

export default MoveButtons
