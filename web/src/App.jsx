import { useState } from 'react'
import { useMarket } from './useMarket.js'
import Ladder from './Ladder.jsx'
import Ticket from './Ticket.jsx'
import Chart from './Chart.jsx'
import { rupees, signed, tone } from './money.js'

export default function App() {
  const { market, result, live, send } = useMarket()
  const [price, setPrice] = useState('')
  const [kind, setKind] = useState('market')

  if (!market) {
    return (
      <main className="waiting">
        <h1>Mini Exchange</h1>
        <p>Opening the market. A free server can take a minute to wake up.</p>
      </main>
    )
  }

  const { account } = market
  const change = market.last - market.start
  const pickPrice = (paise) => {
    setKind('limit')
    setPrice((paise / 100).toFixed(2))
  }

  return (
    <main>
      <header>
        <div>
          <h1>Mini Exchange</h1>
          <p>Practice money and a made-up stock. Not real market data.</p>
        </div>
        <div className="quote">
          <span className="symbol">DEMO {live ? '' : '(reconnecting)'}</span>
          <strong>{rupees(market.last)}</strong>
          <span className={tone(change)}>{signed(change)}</span>
        </div>
      </header>

      <dl className="account">
        <div><dt>Total value</dt><dd>{rupees(account.total)}</dd></div>
        <div><dt>Cash</dt><dd>{rupees(account.cash)}</dd></div>
        <div>
          <dt>Shares held</dt>
          <dd>{account.shares}{account.shares > 0 && <small> at {rupees(account.average)}</small>}</dd>
        </div>
        <div><dt>Booked profit or loss</dt><dd className={tone(account.realized)}>{signed(account.realized)}</dd></div>
        <div><dt>Open profit or loss</dt><dd className={tone(account.unrealized)}>{signed(account.unrealized)}</dd></div>
      </dl>

      <div className="layout">
        <section className="book">
          <h2>Order book</h2>
          <p className="hint">Best price fills first. At the same price, the oldest order goes first. Tap a price to use it.</p>
          <Ladder bids={market.bids} asks={market.asks} last={market.last} orders={market.orders} onPick={pickPrice} />
        </section>

        <section className="trade">
          <h2>Place an order</h2>
          <Ticket kind={kind} setKind={setKind} price={price} setPrice={setPrice} last={market.last}
                  send={send} result={result} live={live} />

          <h2>Your waiting orders</h2>
          {market.orders.length === 0 ? (
            <p className="empty">None. A limit order that cannot fill now will wait here.</p>
          ) : (
            <ul className="orders">
              {market.orders.map((o) => (
                <li key={o.id}>
                  <span>
                    <b className={o.side === 'buy' ? 'buy' : 'sell'}>{o.side === 'buy' ? 'Buy' : 'Sell'}</b>{' '}
                    {o.qty} at {rupees(o.price)}
                    <small>{o.ahead === 0 ? 'You are next in line' : `${o.ahead} shares ahead of you`}</small>
                  </span>
                  <button onClick={() => send({ type: 'cancel', id: o.id })}>Cancel</button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="activity">
          <h2>Price</h2>
          <Chart points={market.history} />
          <h2>Latest trades</h2>
          <table>
            <thead><tr><th>Side</th><th>Price</th><th>Shares</th></tr></thead>
            <tbody>
              {market.tape.map((t, i) => (
                <tr key={i} className={t.yours ? 'mine' : ''}>
                  <td className={(t.yours || t.side) === 'buy' ? 'buy' : 'sell'}>
                    {t.yours ? `You ${t.yours === 'buy' ? 'bought' : 'sold'}` : t.side === 'buy' ? 'Buy' : 'Sell'}
                  </td>
                  <td>{rupees(t.price)}</td>
                  <td>{t.qty}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <button className="reset" onClick={() => send({ type: 'reset' })}>Start again</button>
        </section>
      </div>
    </main>
  )
}
