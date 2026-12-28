import CategoryIcon from '../../components/CategoryIcon.tsx'
import type { Category } from './api.ts'
import styles from './CategoriesScreen.module.css'
import { useDragOrder } from './useDragOrder.ts'

type CategoryGridProps = {
  categories: Category[]
  /** The order cannot change while the last one is being saved. */
  saving: boolean
  /** The category that was edited last. */
  focusId: number | undefined
  onOpen: (category: Category) => void
  onReorder: (movedId: number, ids: number[]) => void
}

function CategoryGrid({ categories, saving, focusId, onOpen, onReorder }: CategoryGridProps) {
  const ids = categories.map((category) => category.id)
  const { drag, handleDown, gridProps } = useDragOrder(ids, saving, onReorder)

  return (
    <ul className={styles.grid} {...gridProps}>
      {categories.map((category) => (
        <li key={category.id} style={{ order: drag?.order.indexOf(category.id) }}>
          <button
            className={drag?.id === category.id ? styles.held : styles.tile}
            type="button"
            aria-label={`Edit ${category.name}`}
            autoFocus={category.id === focusId}
            onPointerDown={(event) => handleDown(event, category.id)}
            onClick={() => onOpen(category)}
          >
            <span className={styles.circle}>
              <CategoryIcon name={category.icon} />
            </span>
            <span className={styles.name}>{category.name}</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

export default CategoryGrid
