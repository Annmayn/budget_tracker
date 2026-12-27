import { useState } from 'react'
import Icon from '../../components/Icon.tsx'
import type { Space } from './api.ts'
import SpaceMenu from './SpaceMenu.tsx'
import styles from './SpaceShell.module.css'

type SpaceShellProps = {
  spaces: Space[]
  onLoggedOut: () => void
}

/** The frame around every screen of a space: its name, and the menu to switch. */
function SpaceShell({ spaces, onLoggedOut }: SpaceShellProps) {
  const [openId, setOpenId] = useState(
    () => spaces.find((space) => space.archived_at === null)?.id ?? null,
  )
  const [menuOpen, setMenuOpen] = useState(false)
  const openSpace = spaces.find((space) => space.id === openId)

  return (
    <>
      <header className={styles.header}>
        <button
          className={styles.spaceButton}
          type="button"
          aria-haspopup="dialog"
          onClick={() => setMenuOpen(true)}
        >
          <span className={styles.spaceName}>{openSpace?.name ?? 'Your spaces'}</span>
          <Icon name="chevron-down" size={20} />
        </button>
      </header>
      <main className={styles.empty}>
        <h1 className={styles.emptyTitle}>
          {openSpace === undefined ? 'No space is open' : 'Nothing here yet'}
        </h1>
        <p className={styles.emptyText}>
          {openSpace === undefined
            ? 'All your spaces are archived.'
            : `Amounts in this space are in ${openSpace.main_currency}.`}
        </p>
      </main>
      {menuOpen && (
        <SpaceMenu
          spaces={spaces}
          openSpaceId={openId}
          onSwitch={(space) => setOpenId(space.id)}
          onClose={() => setMenuOpen(false)}
          onLoggedOut={onLoggedOut}
        />
      )}
    </>
  )
}

export default SpaceShell
