import type { ReactNode } from 'react'
import ring from '../../images/ring.svg'
import styles from './AuthLayout.module.css'

type AuthLayoutProps = {
  title: string
  size: 'tall' | 'short'
  children: ReactNode
}

/** The header with its ring, above a form. */
function AuthLayout({ title, size, children }: AuthLayoutProps) {
  return (
    <>
      <header className={`${styles.header} ${styles[size]}`}>
        <img className={styles.ring} src={ring} alt="" />
        <h1 className={styles.title}>{title}</h1>
      </header>
      <main className={styles.content}>{children}</main>
    </>
  )
}

export default AuthLayout
