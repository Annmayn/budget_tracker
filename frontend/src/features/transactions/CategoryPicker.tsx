import { useEffect, useRef } from 'react'
import CategoryIcon from '../../components/CategoryIcon.tsx'
import type { Category } from '../categories/api.ts'
import styles from './TransactionForm.module.css'

type CategoryPickerProps = {
  categories: Category[]
  /** The id of the picked category, or null while there is none. */
  value: number | null
  onChange: (categoryId: number) => void
}

function CategoryPicker({ categories, value, onChange }: CategoryPickerProps) {
  const gridRef = useRef<HTMLDivElement>(null)

  // Only at the start: the category of a saved transaction can be further down the list.
  useEffect(() => {
    const picked = gridRef.current?.querySelector('[aria-pressed="true"]')
    picked?.scrollIntoView({ block: 'nearest' })
  }, [])

  return (
    <div className={styles.grid} ref={gridRef}>
      {categories.map((category) => (
        <button
          className={styles.tile}
          type="button"
          key={category.id}
          aria-pressed={category.id === value}
          onClick={() => onChange(category.id)}
        >
          <span className={styles.circle}>
            <CategoryIcon name={category.icon} />
          </span>
          <span className={styles.tileName}>{category.name}</span>
        </button>
      ))}
    </div>
  )
}

export default CategoryPicker
