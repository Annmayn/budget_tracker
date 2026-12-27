import { useEffect, useId, useRef, useState } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import { logOut } from '../auth/api.ts'
import type { Space } from './api.ts'
import NewSpaceForm from './NewSpaceForm.tsx'
import styles from './SpaceMenu.module.css'

type SpaceMenuProps = {
  spaces: Space[]
  openSpaceId: number | null
  onSwitch: (space: Space) => void
  onCreated: (space: Space) => void
  onClose: () => void
  onLoggedOut: () => void
}

function SpaceMenu({
  spaces,
  openSpaceId,
  onSwitch,
  onCreated,
  onClose,
  onLoggedOut,
}: SpaceMenuProps) {
  const titleId = useId()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const [creating, setCreating] = useState(false)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const activeSpaces = spaces.filter((space) => space.archived_at === null)

  useEffect(() => {
    dialogRef.current?.showModal()
  }, [])

  // Closing the dialog itself, not only removing it, gives the focus back to the
  // button that opened it. `onClose` follows from the dialog's close event.
  function close() {
    dialogRef.current?.close()
  }

  function handleSwitch(space: Space) {
    onSwitch(space)
    close()
  }

  function handleCreated(space: Space) {
    onCreated(space)
    // Closed while it was being created: do not pull the user out of another space.
    if (dialogRef.current !== null) handleSwitch(space)
  }

  async function handleLogOut() {
    setSending(true)
    setError(null)
    try {
      await logOut()
      onLoggedOut()
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  return (
    <dialog
      ref={dialogRef}
      className={styles.sheet}
      aria-labelledby={titleId}
      onClose={onClose}
      onClick={(event) => {
        // Only the backdrop: the content covers the whole dialog.
        if (event.target === event.currentTarget) close()
      }}
    >
      <div className={styles.content}>
        <div className={styles.heading}>
          <h2 className={styles.title} id={titleId}>
            {creating ? 'New space' : 'Your spaces'}
          </h2>
          <button className={styles.iconButton} type="button" aria-label="Close" onClick={close}>
            <Icon name="close" size={24} />
          </button>
        </div>
        {creating ? (
          <NewSpaceForm onCreated={handleCreated} />
        ) : (
          <>
            <ul className={styles.list}>
              {activeSpaces.map((space) => (
                <li key={space.id}>
                  <button
                    className={styles.space}
                    type="button"
                    aria-current={space.id === openSpaceId ? 'true' : undefined}
                    onClick={() => handleSwitch(space)}
                  >
                    <span className={styles.spaceText}>
                      <span className={styles.spaceName}>{space.name}</span>
                      <span className={styles.detail}>{space.main_currency}</span>
                    </span>
                    {space.id === openSpaceId && <Icon name="check" size={24} />}
                  </button>
                </li>
              ))}
            </ul>
            <button
              className={styles.action}
              type="button"
              disabled={sending}
              onClick={() => setCreating(true)}
            >
              <Icon name="plus" />
              New space
            </button>
            <div className={styles.section}>
              <button
                className={styles.action}
                type="button"
                disabled={sending}
                onClick={handleLogOut}
              >
                <Icon name="log-out" />
                Log out
              </button>
            </div>
            {error !== null && (
              <div className={styles.error}>
                <ErrorMessage message={error} />
              </div>
            )}
          </>
        )}
      </div>
    </dialog>
  )
}

export default SpaceMenu
