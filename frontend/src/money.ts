// Always English, like the rest of the app, so that it matches the keypad's decimal point.
const wholeFormat = new Intl.NumberFormat('en')

/** Groups the thousands of an amount that is still being typed: `1234.` becomes `1,234.` */
export function formatTypedAmount(typed: string): string {
  const [whole, fraction] = typed.split('.')
  const grouped = wholeFormat.format(BigInt(whole))
  return fraction === undefined ? grouped : `${grouped}.${fraction}`
}

const amountFormat = new Intl.NumberFormat('en', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

// `format` takes a decimal string as it is, without rounding it to a JavaScript number first.
function isDecimal(value: string): value is `${number}` {
  return /^\d+(\.\d+)?$/.test(value)
}

/** An amount from the API: `1234.50` becomes `1,234.50`, in every currency. */
export function formatAmount(amount: string): string {
  return isDecimal(amount) ? amountFormat.format(amount) : amount
}
