import { useState } from 'react'
import { getMessage } from '../../api/client.ts'
import Icon from '../../components/Icon.tsx'
import CategoriesScreen from '../categories/CategoriesScreen.tsx'
import type { Space } from './api.ts'
import { readLastSpaceId, saveLastSpaceId } from './lastSpace.ts'
import SpaceMenu from './SpaceMenu.tsx'
import styles from './SpaceShell.module.css'

function pickSpaceId(spaces: Space[]): number | null {
  const active = spaces.filter((space) => space.archived_at === null)
  const lastId = readLastSpaceId()
  const picked = active.find((space) => space.id === lastId) ?? active[0]
  return picked?.id ?? null
}

type SpaceShellProps = {
  initialSpaces: Space[]
  onLoggedOut: () => void
}

/** The frame around every screen of a space: its name, and the menu to switch. */
function SpaceShell({ initialSpaces, onLoggedOut }: SpaceShellProps) {
  const [spaces, setSpaces] = useState(initialSpaces)
  const [openId, setOpenId] = useState(() => pickSpaceId(initialSpaces))
  const [menuOpen, setMenuOpen] = useState(false)
  const [categoriesOpen, setCategoriesOpen] = useState(false)
  // The button that led away takes the focus again after coming back.
  const [cameBack, setCameBack] = useState(false)
  // Kept here, so they outlast the menu: closing it does not stop a request.
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const openSpace = spaces.find((space) => space.id === openId)

  function switchTo(space: Space) {
    setOpenId(space.id)
    saveLastSpaceId(space.id)
  }

  function handleCreated(space: Space) {
    setSpaces((current) => [...current, space])
  }

  function handleChanged(changed: Space) {
    setSpaces((current) => current.map((space) => (space.id === changed.id ? changed : space)))
    // Restoring a space while none is open opens it.
    if (openSpace === undefined && changed.archived_at === null) switchTo(changed)
  }

  function closeMenu() {
    setMenuOpen(false)
    setError(null)
  }

  async function send(request: () => Promise<void>) {
    setSending(true)
    setError(null)
    try {
      await request()
    } catch (reason) {
      setError(getMessage(reason))
    }
    setSending(false)
  }

  if (categoriesOpen && openSpace !== undefined) {
    return (
      <CategoriesScreen
        spaceId={openSpace.id}
        onBack={() => {
          setCategoriesOpen(false)
          setCameBack(true)
        }}
      />
    )
  }

  return (
    <>
      <header className={styles.header}>
        <button
          className={styles.spaceButton}
          type="button"
          aria-haspopup="dialog"
          autoFocus={cameBack}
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
          sending={sending}
          error={error}
          send={send}
          onSwitch={switchTo}
          onCreated={handleCreated}
          onChanged={handleChanged}
          onOpenCategories={() => {
            closeMenu()
            setCategoriesOpen(true)
          }}
          onClose={closeMenu}
          onLoggedOut={onLoggedOut}
        />
      )}
    </>
  )
}

export default SpaceShell
