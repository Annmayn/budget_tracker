import { useLayoutEffect } from 'react'
import Icon from '../../components/Icon.tsx'
import styles from './CategoriesScreen.module.css'

type ScreenHeaderProps = {
  title: string
  onBack: () => void
}

function ScreenHeader({ title, onBack }: ScreenHeaderProps) {
  // The page keeps its scroll position when one screen replaces another. A layout effect,
  // so that a control further down can still take the focus and scroll into view.
  useLayoutEffect(() => {
    window.scrollTo(0, 0)
  }, [])

  return (
    <header className={styles.header}>
      {/* Takes the focus, because the control that opened this screen is gone. */}
      <button className={styles.back} type="button" aria-label="Back" autoFocus onClick={onBack}>
        <Icon name="arrow-left" size={24} />
      </button>
      <h1 className={styles.title}>{title}</h1>
    </header>
  )
}

export default ScreenHeader
