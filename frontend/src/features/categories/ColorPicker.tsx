import { useId } from 'react'
import Icon from '../../components/Icon.tsx'
import styles from './CategoryForm.module.css'
import { COLORS, getColorValue } from './colors.ts'

type ColorPickerProps = {
  value: string
  onChange: (color: string) => void
}

function ColorPicker({ value, onChange }: ColorPickerProps) {
  const id = useId()

  return (
    <fieldset className={styles.field}>
      <legend className={styles.legend}>Colour in the chart</legend>
      <div className={styles.options}>
        {COLORS.map((color) => (
          <label className={styles.color} key={color}>
            <input
              type="radio"
              name={id}
              aria-label={color}
              checked={color === value}
              onChange={() => onChange(color)}
              style={{ color: getColorValue(color) }}
            />
            {color === value && <Icon name="check" />}
          </label>
        ))}
      </div>
    </fieldset>
  )
}

export default ColorPicker
