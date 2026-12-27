import alert from '../images/icons/alert.svg'
import check from '../images/icons/check.svg'
import chevronDown from '../images/icons/chevron-down.svg'
import close from '../images/icons/close.svg'
import logOut from '../images/icons/log-out.svg'
import plus from '../images/icons/plus.svg'
import styles from './Icon.module.css'

// Drawings from the open-source Lucide set.
const ICONS = {
  alert,
  check,
  'chevron-down': chevronDown,
  close,
  'log-out': logOut,
  plus,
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
