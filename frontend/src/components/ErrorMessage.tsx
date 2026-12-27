import Icon from './Icon.tsx'
import styles from './form.module.css'

type ErrorMessageProps = {
  message: string
}

function ErrorMessage({ message }: ErrorMessageProps) {
  return (
    <p className={styles.error} role="alert">
      <Icon name="alert" />
      {message}
    </p>
  )
}

export default ErrorMessage
