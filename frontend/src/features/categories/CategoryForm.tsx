import { useId, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { getMessage } from '../../api/client.ts'
import ErrorMessage from '../../components/ErrorMessage.tsx'
import TextField from '../../components/TextField.tsx'
import formStyles from '../../components/form.module.css'
import { createCategory } from './api.ts'
import type { Category, CategoryType } from './api.ts'
import screenStyles from './CategoriesScreen.module.css'
import styles from './CategoryForm.module.css'
import CategoryIcon from './CategoryIcon.tsx'
import ScreenHeader from './ScreenHeader.tsx'

const TYPES: { type: CategoryType; label: string }[] = [
  { type: 'expense', label: 'Expense' },
  { type: 'income', label: 'Income' },
]

// What every new category gets, until it can be chosen.
const ICON = 'utensils'
const COLOR = 'orange'

type CategoryFormProps = {
  spaceId: number
  onSaved: (category: Category) => void
  onBack: () => void
}

function CategoryForm({ spaceId, onSaved, onBack }: CategoryFormProps) {
  const typeId = useId()
  const formRef = useRef<HTMLFormElement>(null)
  const [name, setName] = useState('')
  const [type, setType] = useState<CategoryType>('expense')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setSending(true)
    setError(null)
    try {
      onSaved(await createCategory(spaceId, { name, icon: ICON, color: COLOR, type }))
      // Already left while it was being saved: do not close what is open now.
      if (formRef.current !== null) onBack()
    } catch (reason) {
      setError(getMessage(reason))
      setSending(false)
    }
  }

  return (
    <>
      <ScreenHeader title="New category" onBack={onBack} />
      <main className={styles.column}>
        <form className={styles.column} ref={formRef} onSubmit={handleSubmit}>
          <div className={styles.fields}>
            <div className={styles.top}>
              <span className={styles.preview}>
                <CategoryIcon name={ICON} size={44} />
              </span>
              <div className={styles.name}>
                <TextField
                  label="Name"
                  required
                  maxLength={100}
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                />
              </div>
            </div>
            <fieldset className={styles.field}>
              <legend className={styles.legend}>Type</legend>
              <div className={styles.types}>
                {TYPES.map((option) => (
                  <label className={styles.type} key={option.type}>
                    <input
                      type="radio"
                      name={typeId}
                      checked={option.type === type}
                      onChange={() => setType(option.type)}
                    />
                    {option.label}
                  </label>
                ))}
              </div>
            </fieldset>
          </div>
          <div className={screenStyles.footer}>
            {error !== null && <ErrorMessage message={error} />}
            <button className={formStyles.submit} type="submit" disabled={sending}>
              {sending ? 'Adding…' : 'Add category'}
            </button>
          </div>
        </form>
      </main>
    </>
  )
}

export default CategoryForm
