import Icon from '../../components/Icon.tsx'
import styles from './DateField.module.css'
import { formatDay, moveDay } from './dates.ts'

type DateFieldProps = {
  /** `YYYY-MM-DD` */
  value: string
  onChange: (day: string) => void
}

function DateField({ value, onChange }: DateFieldProps) {
  return (
    <div className={styles.field}>
      <button
        className={styles.step}
        type="button"
        aria-label="One day earlier"
        onClick={() => onChange(moveDay(value, -1))}
      >
        <Icon name="chevron-left" />
      </button>
      <label className={styles.date}>
        <Icon name="calendar" size={20} />
        {formatDay(value)}
        {/* Invisible on top of the text, so that a tap opens the device's own picker. */}
        <input
          className={styles.input}
          type="date"
          aria-label="Date"
          required
          max="9999-12-31"
          value={value}
          // Without this, a click on a computer only selects a part of the date.
          onClick={(event) => event.currentTarget.showPicker()}
          onChange={(event) => {
            // Empty after "Clear" in the picker: a transaction always has a date.
            if (event.target.value !== '') onChange(event.target.value)
          }}
        />
      </label>
      <button
        className={styles.step}
        type="button"
        aria-label="One day later"
        onClick={() => onChange(moveDay(value, 1))}
      >
        <Icon name="chevron-right" />
      </button>
    </div>
  )
}

export default DateField
