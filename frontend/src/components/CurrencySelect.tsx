import { useId } from 'react'
import type { Currency } from '../features/spaces/api.ts'
import Icon from './Icon.tsx'
import styles from './form.module.css'

const CURRENCY_NAMES: Record<Currency, string> = {
  USD: 'US dollar',
  EUR: 'Euro',
  NPR: 'Nepalese rupee',
  CAD: 'Canadian dollar',
  INR: 'Indian rupee',
  KRW: 'South Korean won',
}

function isCurrency(value: string): value is Currency {
  return Object.hasOwn(CURRENCY_NAMES, value)
}

type CurrencySelectProps = {
  label: string
  value: Currency | null
  onChange: (currency: Currency) => void
}

function CurrencySelect({ label, value, onChange }: CurrencySelectProps) {
  const id = useId()

  return (
    <div>
      <label className={styles.label} htmlFor={id}>
        {label}
      </label>
      <div className={styles.selectBox}>
        <select
          className={`${styles.input} ${styles.select}`}
          id={id}
          required
          value={value ?? ''}
          onChange={(event) => {
            if (isCurrency(event.target.value)) onChange(event.target.value)
          }}
        >
          <option value="" disabled>
            Choose a currency
          </option>
          {Object.entries(CURRENCY_NAMES).map(([code, name]) => (
            <option key={code} value={code}>
              {code}, {name}
            </option>
          ))}
        </select>
        <Icon name="chevron-down" size={20} />
      </div>
    </div>
  )
}

export default CurrencySelect
