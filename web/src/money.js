// The server counts in paise; the screen shows rupees.
const format = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  minimumFractionDigits: 2,
})

export const rupees = (paise) => format.format(paise / 100)
export const signed = (paise) => (paise > 0 ? '+' : '') + rupees(paise)
export const tone = (n) => (n > 0 ? 'up' : n < 0 ? 'down' : '')
