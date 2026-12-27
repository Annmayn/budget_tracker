import { useEffect, useRef } from 'react'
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
  const errorRef = useRef<HTMLDivElement>(null)

  // The error is added below the buttons, where the footer would cover it.
  useEffect(() => {
    if (error !== null) errorRef.current?.scrollIntoView({ block: 'nearest' })
  }, [error])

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
      {error !== null && (
        <div className={styles.moveError} ref={errorRef}>
          <ErrorMessage message={error} />
        </div>
      )}
    </fieldset>
  )
}

export default MoveButtons
