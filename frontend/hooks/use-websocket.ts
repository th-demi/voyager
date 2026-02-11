'use client'

import useWebSocketBase from 'react-use-websocket'

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

export function useWebSocket(path: string) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null
  
  const { lastMessage, readyState, sendMessage } = useWebSocketBase(
    `${WS_URL}${path}?token=${token}`,
    {
      shouldReconnect: () => true,
      reconnectInterval: 3000,
      reconnectAttempts: 10,
    }
  )

  return {
    lastMessage,
    readyState,
    sendMessage,
    isConnected: readyState === 1,
  }
}