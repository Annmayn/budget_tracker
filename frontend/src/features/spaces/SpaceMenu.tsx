import { useEffect, useId, useRef, useState } from 'react'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import Icon from '../../components/Icon.tsx'
import { logOut } from '../auth/api.ts'
import { archiveSpace, restoreSpace } from './api.ts'
import type { Space } from './api.ts'
import ArchivedSpaces from './ArchivedSpaces.tsx'
import NewSpaceForm from './NewSpaceForm.tsx'
import SpaceRow from './SpaceRow.tsx'
import styles from './SpaceMenu.module.css'

type SpaceMenuProps = {
  spaces: Space[]
  openSpaceId: number | null
  sending: boolean
  error: string | null
  send: (request: () => Promise<void>) => void
  onSwitch: (space: Space) => void
  onCreated: (space: Space) => void
  onChanged: (space: Space) => void
  onOpenCategories: () => void
  onClose: () => void
  onLoggedOut: () => void
}

function SpaceMenu({
  spaces,
  openSpaceId,
  sending,
  error,
  send,
  onSwitch,
  onCreated,
  onChanged,
  onOpenCategories,
  onClose,
  onLoggedOut,
}: SpaceMenuProps) {
  const titleId = useId()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const [creating, setCreating] = useState(false)
  const activeSpaces = spaces.filter((space) => space.archived_at === null)
  const archivedSpaces = spaces.filter((space) => space.archived_at !== null)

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

  function handleArchive(space: Space) {
    send(async () => onChanged(await archiveSpace(space.id)))
  }

  function handleRestore(space: Space) {
    send(async () => onChanged(await restoreSpace(space.id)))
  }

  function handleLogOut() {
    send(async () => {
      await logOut()
      onLoggedOut()
    })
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
                <SpaceRow
                  key={space.id}
                  space={space}
                  isOpen={space.id === openSpaceId}
                  sending={sending}
                  onSwitch={() => handleSwitch(space)}
                  onArchive={() => handleArchive(space)}
                />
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
            {archivedSpaces.length > 0 && (
              <ArchivedSpaces
                spaces={archivedSpaces}
                sending={sending}
                onRestore={handleRestore}
              />
            )}
            {openSpaceId !== null && (
              <div className={styles.section}>
                <button
                  className={styles.action}
                  type="button"
                  disabled={sending}
                  onClick={onOpenCategories}
                >
                  <Icon name="shapes" />
                  Categories
                </button>
              </div>
            )}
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
