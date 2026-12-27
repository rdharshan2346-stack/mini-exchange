import { rupees } from './money.js'

function Row({ side, price, qty, largest, mine, onPick }) {
  return (
    <button className={`row ${side}`} onClick={() => onPick(price)}>
      <span className="bar" style={{ width: `${(qty / largest) * 100}%` }} />
      <span className="price">{rupees(price)}</span>
      <span className="mine">{mine ? `yours ${mine}` : ''}</span>
      <span className="qty">{qty}</span>
    </button>
  )
}

export default function Ladder({ bids, asks, last, orders, onPick }) {
  const largest = Math.max(1, ...bids.map((l) => l[1]), ...asks.map((l) => l[1]))
  const mine = (side, price) =>
    orders.filter((o) => o.side === side && o.price === price).reduce((sum, o) => sum + o.qty, 0)
  const spread = bids.length && asks.length ? asks[0][0] - bids[0][0] : null

  return (
    <div className="ladder">
      <div className="head"><span>Price</span><span>Shares</span></div>
      {[...asks].reverse().map(([price, qty]) => (
        <Row key={price} side="sell" price={price} qty={qty} largest={largest} mine={mine('sell', price)} onPick={onPick} />
      ))}
      <div className="middle">
        <span>Last trade {rupees(last)}</span>
        {spread !== null && <span>Gap {rupees(spread)}</span>}
      </div>
      {bids.map(([price, qty]) => (
        <Row key={price} side="buy" price={price} qty={qty} largest={largest} mine={mine('buy', price)} onPick={onPick} />
      ))}
    </div>
  )
}
