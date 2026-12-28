import { useId } from 'react'
import CategoryIcon from '../../components/CategoryIcon.tsx'
import styles from './CategoryForm.module.css'
import { ICON_GROUPS } from './icons.ts'

/** What a screen reader says for a drawing: `gamepad-2` becomes "gamepad". */
function getLabel(icon: string): string {
  return icon.replace(/-\d+$/, '').replaceAll('-', ' ')
}

type IconPickerProps = {
  value: string
  onChange: (icon: string) => void
}

function IconPicker({ value, onChange }: IconPickerProps) {
  const id = useId()

  return (
    <fieldset className={styles.field}>
      <legend className={styles.legend}>Icon</legend>
      {ICON_GROUPS.map(({ title, icons }) => (
        <div key={title} role="group" aria-labelledby={`${id}-${title}`}>
          <h2 className={styles.groupTitle} id={`${id}-${title}`}>
            {title}
          </h2>
          <div className={styles.options}>
            {icons.map((icon) => (
              <label className={styles.icon} key={icon}>
                <input
                  type="radio"
                  name={id}
                  aria-label={getLabel(icon)}
                  checked={icon === value}
                  onChange={() => onChange(icon)}
                />
                <CategoryIcon name={icon} size={25} />
              </label>
            ))}
          </div>
        </div>
      ))}
    </fieldset>
  )
}

export default IconPicker
