import { rupees } from './money.js'

export default function Chart({ points }) {
  if (points.length < 2) return null
  const low = Math.min(...points)
  const high = Math.max(...points)
  const span = high - low || 1
  const line = points
    .map((p, i) => `${(i / (points.length - 1)) * 300},${90 - ((p - low) / span) * 80}`)
    .join(' ')
  return (
    <figure>
      <svg viewBox="0 0 300 100" preserveAspectRatio="none" role="img"
           aria-label={`Recent price, between ${rupees(low)} and ${rupees(high)}`}>
        <polyline points={line} />
      </svg>
      <figcaption><span>Low {rupees(low)}</span><span>High {rupees(high)}</span></figcaption>
    </figure>
  )
}
