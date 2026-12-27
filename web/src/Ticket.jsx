import { useState } from 'react'
import { rupees } from './money.js'

export default function Ticket({ kind, setKind, price, setPrice, last, send, result, live }) {
  const [side, setSide] = useState('buy')
  const [qty, setQty] = useState('10')

  const amount = Number(qty)
  const paise = Math.round(Number(price) * 100)
  const unit = kind === 'limit' ? paise : last
  const estimate = amount > 0 && unit > 0 ? amount * unit : 0

  const submit = (event) => {
    event.preventDefault()
    send({ type: 'order', side, kind, qty: amount, price: kind === 'limit' && price !== '' ? paise : null })
  }

  return (
    <form onSubmit={submit}>
      <div className="switch" role="group" aria-label="Buy or sell">
        {['buy', 'sell'].map((s) => (
          <button type="button" key={s} className={side === s ? `on ${s}` : ''} aria-pressed={side === s} onClick={() => setSide(s)}>
            {s === 'buy' ? 'Buy' : 'Sell'}
          </button>
        ))}
      </div>
      <div className="switch" role="group" aria-label="Order type">
        {[['market', 'Now, at market price'], ['limit', 'At my price']].map(([k, label]) => (
          <button type="button" key={k} className={kind === k ? 'on' : ''} aria-pressed={kind === k}
                  onClick={() => { setKind(k); if (k === 'limit' && !price) setPrice((last / 100).toFixed(2)) }}>
            {label}
          </button>
        ))}
      </div>
      <label>
        Shares
        <input inputMode="numeric" type="number" min="1" max="1000" step="1" required value={qty} onChange={(e) => setQty(e.target.value)} />
      </label>
      {kind === 'limit' && (
        <label>
          Price in ₹
          <input inputMode="decimal" type="number" min="1" step="0.05" required value={price} onChange={(e) => setPrice(e.target.value)} />
        </label>
      )}
      <p className="estimate">{estimate ? `About ${rupees(estimate)}` : '\u00a0'}</p>
      <button type="submit" className={`place ${side}`} disabled={!live}>
        {side === 'buy' ? 'Place buy order' : 'Place sell order'}
      </button>
      <p className={`message ${result ? (result.ok ? 'ok' : 'error') : ''}`} role="status">{result?.text}</p>
    </form>
  )
}
