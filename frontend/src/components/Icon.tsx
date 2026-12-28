import alert from '../images/icons/alert.svg'
import archive from '../images/icons/archive.svg'
import arrowLeft from '../images/icons/arrow-left.svg'
import check from '../images/icons/check.svg'
import chevronDown from '../images/icons/chevron-down.svg'
import close from '../images/icons/close.svg'
import deleteIcon from '../images/icons/delete.svg'
import logOut from '../images/icons/log-out.svg'
import minusThick from '../images/icons/minus-thick.svg'
import more from '../images/icons/more.svg'
import plus from '../images/icons/plus.svg'
import plusThick from '../images/icons/plus-thick.svg'
import restore from '../images/icons/restore.svg'
import shapes from '../images/icons/shapes.svg'
import styles from './Icon.module.css'

// Drawings from the open-source Lucide set.
const ICONS = {
  alert,
  archive,
  'arrow-left': arrowLeft,
  check,
  'chevron-down': chevronDown,
  close,
  delete: deleteIcon,
  'log-out': logOut,
  'minus-thick': minusThick,
  more,
  plus,
  'plus-thick': plusThick,
  restore,
  shapes,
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
