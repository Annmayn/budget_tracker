// Always English, like the rest of the app, so that it matches the keypad's decimal point.
const wholeFormat = new Intl.NumberFormat('en')

/** Groups the thousands of an amount that is still being typed: `1234.` becomes `1,234.` */
export function formatTypedAmount(typed: string): string {
  const [whole, fraction] = typed.split('.')
  const grouped = wholeFormat.format(BigInt(whole))
  return fraction === undefined ? grouped : `${grouped}.${fraction}`
}
