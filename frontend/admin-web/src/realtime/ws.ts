export type HubSocket = {
  socket: WebSocket
  close: () => void
}

export function wsUrl(path: string): string {
  const envBase = (import.meta.env.VITE_WS_BASE as string | undefined) || ''
  if (envBase) return `${envBase.replace(/\/$/, '')}${path}`
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return `${protocol}://${window.location.host}${path}`
}

export function connectHub(
  path: string,
  options: {
    onMessage?: (data: any) => void
    pingIntervalMs?: number
  } = {},
): HubSocket {
  const socket = new WebSocket(wsUrl(path))
  const pingInterval = options.pingIntervalMs ?? 25_000

  const pingTimer = window.setInterval(() => {
    if (socket.readyState === WebSocket.OPEN) socket.send('ping')
  }, pingInterval)

  socket.addEventListener('message', (evt) => {
    try {
      options.onMessage?.(JSON.parse(evt.data))
    } catch {
      options.onMessage?.(evt.data)
    }
  })

  const close = () => {
    window.clearInterval(pingTimer)
    socket.close()
  }

  return { socket, close }
}

