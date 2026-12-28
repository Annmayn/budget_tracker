import { useId, useRef, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'
import { getMessage } from '../../api/client.ts'
import CategoryIcon from '../../components/CategoryIcon.tsx'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import { createCategory, updateCategory } from './api.ts'
import type { Category, CategoryCreate, CategoryType } from './api.ts'
import screenStyles from './CategoriesScreen.module.css'
import styles from './CategoryForm.module.css'
import ColorPicker from './ColorPicker.tsx'
import { getColorValue } from './colors.ts'
import IconPicker from './IconPicker.tsx'
import ScreenHeader from './ScreenHeader.tsx'

const TYPES: { type: CategoryType; label: string }[] = [
  { type: 'expense', label: 'Expense' },
  { type: 'income', label: 'Income' },
]

const NEW_CATEGORY: CategoryCreate = {
  name: '',
  icon: 'utensils',
  color: 'orange',
  type: 'expense',
}

function getSubmitLabel(isNew: boolean, sending: boolean): string {
  if (isNew) return sending ? 'Adding…' : 'Add category'
  return sending ? 'Saving…' : 'Save changes'
}

type CategoryFormProps = {
  spaceId: number
  /** The category to edit, or null to add one. */
  category: Category | null
  onSaved: (category: Category) => void
  onBack: () => void
  /** Shown below the fields. */
  children?: ReactNode
}

function CategoryForm({ spaceId, category, onSaved, onBack, children }: CategoryFormProps) {
  const typeId = useId()
  const formRef = useRef<HTMLFormElement>(null)
  const [form, setForm] = useState<CategoryCreate>(category ?? NEW_CATEGORY)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function update(changes: Partial<CategoryCreate>) {
    setForm((current) => ({ ...current, ...changes }))
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setSending(true)
    setError(null)
    const { name, icon, color } = form
    try {
      onSaved(
        category === null
          ? await createCategory(spaceId, form)
          : await updateCategory(spaceId, category.id, { name, icon, color }),
      )
      // Already left while it was being saved: do not close what is open now.
      if (formRef.current !== null) onBack()
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  return (
    <>
      <ScreenHeader title={category === null ? 'New category' : 'Edit category'} onBack={onBack} />
      <main className={styles.column}>
        <form className={styles.column} ref={formRef} onSubmit={handleSubmit}>
          <div className={styles.fields}>
            <div className={styles.top}>
              <span className={styles.preview} style={{ borderColor: getColorValue(form.color) }}>
                <CategoryIcon name={form.icon} size={44} />
              </span>
              <div className={styles.name}>
                <TextField
                  label="Name"
                  required
                  maxLength={100}
                  value={form.name}
                  onChange={(event) => update({ name: event.target.value })}
                />
              </div>
            </div>
            {/* The type of a saved category can't change: its transactions would flip. */}
            {category === null && (
              <fieldset className={styles.field}>
                <legend className={styles.legend}>Type</legend>
                <div className={styles.types}>
                  {TYPES.map((option) => (
                    <label className={styles.type} key={option.type}>
                      <input
                        type="radio"
                        name={typeId}
                        checked={option.type === form.type}
                        onChange={() => update({ type: option.type })}
                      />
                      {option.label}
                    </label>
                  ))}
                </div>
              </fieldset>
            )}
            <IconPicker value={form.icon} onChange={(icon) => update({ icon })} />
            <ColorPicker value={form.color} onChange={(color) => update({ color })} />
            {children}
          </div>
          <div className={screenStyles.footer}>
            {error !== null && <ErrorMessage message={error} />}
            <button className={formStyles.submit} type="submit" disabled={sending}>
              {getSubmitLabel(category === null, sending)}
            </button>
          </div>
        </form>
      </main>
    </>
  )
}

export default CategoryForm
