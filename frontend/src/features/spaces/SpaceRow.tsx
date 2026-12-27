import { useState } from 'react'
import Icon from '../../components/Icon.tsx'
import type { Space } from './api.ts'
import styles from './SpaceMenu.module.css'

type SpaceRowProps = {
  space: Space
  isOpen: boolean
  sending: boolean
  onSwitch: () => void
  onArchive: () => void
}

function SpaceRow({ space, isOpen, sending, onSwitch, onArchive }: SpaceRowProps) {
  const [showOptions, setShowOptions] = useState(false)

  return (
    <li>
      <div className={styles.row}>
        <button
          className={styles.space}
          type="button"
          disabled={sending}
          aria-current={isOpen ? 'true' : undefined}
          onClick={onSwitch}
        >
          <span className={styles.spaceText}>
            <span className={styles.spaceName}>{space.name}</span>
            <span className={styles.detail}>{space.main_currency}</span>
          </span>
          {isOpen && <Icon name="check" size={24} />}
        </button>
        {/* The open space can't be archived, so it has no options. */}
        {!isOpen && (
          <button
            className={styles.iconButton}
            type="button"
            aria-label={`Options for ${space.name}`}
            aria-expanded={showOptions}
            onClick={() => setShowOptions(!showOptions)}
          >
            <Icon name="more" size={24} />
          </button>
        )}
      </div>
      {!isOpen && showOptions && (
        <div className={styles.options}>
          <button
            className={styles.archive}
            type="button"
            disabled={sending}
            onClick={onArchive}
          >
            <Icon name="archive" />
            Archive space
          </button>
          <p className={styles.optionsText}>Hides it from this list. Nothing is deleted.</p>
        </div>
      )}
    </li>
  )
}

export default SpaceRow
