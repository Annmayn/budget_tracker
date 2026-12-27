import { useId } from 'react'
import type { ComponentProps } from 'react'
import styles from './form.module.css'

type TextFieldProps = Omit<ComponentProps<'input'>, 'id' | 'className'> & {
  label: string
}

function TextField({ label, ...inputProps }: TextFieldProps) {
  const id = useId()

  return (
    <div>
      <label className={styles.label} htmlFor={id}>
        {label}
      </label>
      <input {...inputProps} className={styles.input} id={id} />
    </div>
  )
}

export default TextField
