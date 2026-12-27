import type { ReactNode } from 'react'

export type IconName = 'alert' | 'chevron-down'

// Drawings from the open-source Lucide set.
const DRAWINGS: Record<IconName, ReactNode> = {
  alert: (
    <>
      <circle cx="12" cy="12" r="10" />
      <path d="M12 8v4M12 16h.01" />
    </>
  ),
  'chevron-down': <path d="m6 9 6 6 6-6" />,
}

type IconProps = {
  name: IconName
  size?: number
}

/** Always decorative: the button or text around it carries the meaning. */
function Icon({ name, size = 22 }: IconProps) {
  return (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {DRAWINGS[name]}
    </svg>
  )
}

export default Icon
