import { useCallback, useEffect, useRef, useState } from 'react'

// Keeps one WebSocket open and reconnects if it drops.
export function useMarket() {
  const [market, setMarket] = useState(null)
  const [result, setResult] = useState(null)
  const [live, setLive] = useState(false)
  const socket = useRef(null)

  useEffect(() => {
    let timer
    let closed = false
    const connect = () => {
      const scheme = location.protocol === 'https:' ? 'wss' : 'ws'
      const ws = new WebSocket(`${scheme}://${location.host}/ws`)
      socket.current = ws
      ws.onopen = () => setLive(true)
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)
        if (data.type === 'market') setMarket(data)
        else setResult({ ...data, at: Date.now() })
      }
      ws.onclose = () => {
        setLive(false)
        if (!closed) timer = setTimeout(connect, 2000)
      }
    }
    connect()
    return () => {
      closed = true
      clearTimeout(timer)
      socket.current?.close()
    }
  }, [])

  const send = useCallback((message) => {
    if (socket.current?.readyState === WebSocket.OPEN) {
      socket.current.send(JSON.stringify(message))
    }
  }, [])

  return { market, result, live, send }
}
