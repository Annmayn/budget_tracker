import { useState } from 'react'
import { getMessage } from '../../api/client.ts'
import Icon from '../../components/Icon.tsx'
import type { CategoryType } from '../categories/api.ts'
import CategoriesScreen from '../categories/CategoriesScreen.tsx'
import AddButtons from '../transactions/AddButtons.tsx'
import type { Transaction } from '../transactions/api.ts'
import TransactionForm from '../transactions/TransactionForm.tsx'
import TransactionList from '../transactions/TransactionList.tsx'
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

/** The form is open, for this transaction or for a new one. */
type OpenForm = { type: CategoryType; transaction: Transaction | null }

/** What is shown in place of the home. */
type Screen = 'categories' | OpenForm

type SpaceShellProps = {
  initialSpaces: Space[]
  onLoggedOut: () => void
}

/** The frame around every screen of a space: its name, and the menu to switch. */
function SpaceShell({ initialSpaces, onLoggedOut }: SpaceShellProps) {
  const [spaces, setSpaces] = useState(initialSpaces)
  const [openId, setOpenId] = useState(() => pickSpaceId(initialSpaces))
  const [menuOpen, setMenuOpen] = useState(false)
  const [screen, setScreen] = useState<Screen | null>(null)
  // The screen that was open last. The button that led there takes the focus again.
  const [closedScreen, setClosedScreen] = useState<Screen | null>(null)
  // Counts the saved and deleted transactions, so that the list loads again.
  const [changeCount, setChangeCount] = useState(0)
  // Kept here, so they outlast the menu: closing it does not stop a request.
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const openSpace = spaces.find((space) => space.id === openId)

  const closedForm = closedScreen === 'categories' ? null : closedScreen

  function switchTo(space: Space) {
    setOpenId(space.id)
    saveLastSpaceId(space.id)
    // Its row must not take the focus when the user comes back to that space.
    setClosedScreen(null)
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

  function closeScreen() {
    setScreen(null)
    setClosedScreen(screen)
  }

  if (screen !== null && openSpace !== undefined) {
    if (screen === 'categories') {
      return <CategoriesScreen spaceId={openSpace.id} onBack={closeScreen} />
    }
    return (
      <TransactionForm
        space={openSpace}
        type={screen.type}
        transaction={screen.transaction}
        onChanged={() => setChangeCount((count) => count + 1)}
        onClose={closeScreen}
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
          autoFocus={closedScreen === 'categories'}
          onClick={() => setMenuOpen(true)}
        >
          <span className={styles.spaceName}>{openSpace?.name ?? 'Your spaces'}</span>
          <Icon name="chevron-down" size={20} />
        </button>
      </header>
      {openSpace === undefined ? (
        <main className={styles.empty}>
          <h1 className={styles.emptyTitle}>No space is open</h1>
          <p className={styles.emptyText}>All your spaces are archived.</p>
        </main>
      ) : (
        <>
          <main className={styles.home}>
            <TransactionList
              // Starts again for each space, and after a request that outlasted its form.
              key={`${openSpace.id}-${changeCount}`}
              spaceId={openSpace.id}
              focusId={closedForm?.transaction?.id}
              onOpen={(transaction, type) => setScreen({ type, transaction })}
            />
          </main>
          <AddButtons
            focusType={closedForm?.transaction === null ? closedForm.type : null}
            onAdd={(type) => setScreen({ type, transaction: null })}
          />
        </>
      )}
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
            setScreen('categories')
          }}
          onClose={closeMenu}
          onLoggedOut={onLoggedOut}
        />
      )}
    </>
  )
}

export default SpaceShell
