import alert from '../images/icons/alert.svg'
import chevronDown from '../images/icons/chevron-down.svg'
import styles from './Icon.module.css'

// Drawings from the open-source Lucide set.
const ICONS = {
  alert,
  'chevron-down': chevronDown,
}

type IconProps = {
  name: keyof typeof ICONS
  size?: number
}

/** Always decorative: the button or text around it carries the meaning. */
function Icon({ name, size = 22 }: IconProps) {
  return (
    <span
      className={styles.icon}
      aria-hidden="true"
      style={{ width: size, height: size, maskImage: `url("${ICONS[name]}")` }}
    />
  )
}

export default Icon
