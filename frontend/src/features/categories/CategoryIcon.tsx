import sprite from '../../images/category-icons.svg'

type CategoryIconProps = {
  name: string
  size?: number
}

/** Always decorative: the name next to it carries the meaning. */
function CategoryIcon({ name, size = 23 }: CategoryIconProps) {
  return (
    <svg aria-hidden="true" width={size} height={size}>
      <use href={`${sprite}#${name}`} />
    </svg>
  )
}

export default CategoryIcon
