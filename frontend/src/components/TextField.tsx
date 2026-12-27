import { useId } from 'react'
import type { ComponentProps } from 'react'
import styles from './form.module.css'

type TextFieldProps = Omit<ComponentProps<'input'>, 'id' | 'className'> & {
  label: string
  hint?: string
}

function TextField({ label, hint, ...inputProps }: TextFieldProps) {
  const id = useId()
  const hintId = useId()

  return (
    <div>
      <label className={styles.label} htmlFor={id}>
        {label}
      </label>
      <input
        {...inputProps}
        className={styles.input}
        id={id}
        aria-describedby={hint === undefined ? undefined : hintId}
      />
      {hint !== undefined && (
        <p className={styles.hint} id={hintId}>
          {hint}
        </p>
      )}
    </div>
  )
}

export default TextField
