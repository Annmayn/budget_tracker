import ErrorMessage from './ErrorMessage.tsx'
import formStyles from './form.module.css'
import styles from './LoadError.module.css'

type LoadErrorProps = {
  message: string
  onRetry: () => void
}

/** Shown in place of something that could not be loaded. */
function LoadError({ message, onRetry }: LoadErrorProps) {
  return (
    <div className={styles.failed}>
      <ErrorMessage message={message} />
      <button className={formStyles.submit} type="button" onClick={onRetry}>
        Try again
      </button>
    </div>
  )
}

export default LoadError
