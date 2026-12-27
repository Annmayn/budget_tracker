import { useState } from 'react'
import Icon from '../../components/Icon.tsx'
import type { Space } from './api.ts'
import styles from './SpaceMenu.module.css'

type ArchivedSpacesProps = {
  spaces: Space[]
  sending: boolean
  onRestore: (space: Space) => void
}

function ArchivedSpaces({ spaces, sending, onRestore }: ArchivedSpacesProps) {
  const [expanded, setExpanded] = useState(false)

  return (
    <>
      <button
        className={styles.action}
        type="button"
        aria-expanded={expanded}
        onClick={() => setExpanded(!expanded)}
      >
        <Icon name="archive" />
        <span className={styles.archivedTitle}>Archived spaces ({spaces.length})</span>
        <Icon name="chevron-down" size={20} />
      </button>
      {expanded && (
        <ul className={styles.list}>
          {spaces.map((space) => (
            <li className={styles.archived} key={space.id}>
              <span className={styles.archivedName}>{space.name}</span>
              <button
                className={styles.restore}
                type="button"
                aria-label={`Restore ${space.name}`}
                disabled={sending}
                onClick={() => onRestore(space)}
              >
                <Icon name="restore" size={18} />
                Restore
              </button>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

export default ArchivedSpaces
