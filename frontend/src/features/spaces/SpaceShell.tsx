import type { Space } from './api.ts'
import styles from './SpaceShell.module.css'

type SpaceShellProps = {
  spaces: Space[]
}

/** The frame around every screen of a space. */
function SpaceShell({ spaces }: SpaceShellProps) {
  const openSpace = spaces.find((space) => space.archived_at === null)

  return (
    <>
      <header className={styles.header}>
        <p className={styles.spaceName}>{openSpace?.name ?? 'Your spaces'}</p>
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
    </>
  )
}

export default SpaceShell
