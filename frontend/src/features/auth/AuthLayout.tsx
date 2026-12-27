import type { ReactNode } from 'react'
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
        <svg className={styles.ring} aria-hidden="true" viewBox="0 0 152 152">
          <g fill="none" strokeWidth="26">
            <circle className={styles.arc1} cx="76" cy="76" r="62" />
            <circle className={styles.arc2} cx="76" cy="76" r="62" />
            <circle className={styles.arc3} cx="76" cy="76" r="62" />
          </g>
        </svg>
        <h1 className={styles.title}>{title}</h1>
      </header>
      <main className={styles.content}>{children}</main>
    </>
  )
}

export default AuthLayout
