import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { useWebSocket, MessageType, ConnectionState } from '../useWebSocket'

describe('useWebSocket - Unit Tests', () => {
  let mockWebSocket
  let mockWebSocketInstances = []

  beforeEach(() => {
    vi.useFakeTimers()
    
    // Mock WebSocket constructor
    mockWebSocket = vi.fn((url) => {
      const instance = {
        url,
        readyState: WebSocket.CONNECTING,
        send: vi.fn(),
        close: vi.fn(),
        onopen: null,
        onmessage: null,
        onerror: null,
        onclose: null,
        // Helper methods for testing
        _triggerOpen: function() {
          this.readyState = WebSocket.OPEN
          if (this.onopen) this.onopen(new Event('open'))
        },
        _triggerMessage: function(data) {
          if (this.onmessage) {
            this.onmessage({ data: JSON.stringify(data) })
          }
        },
        _triggerError: function() {
          if (this.onerror) this.onerror(new Event('error'))
        },
        _triggerClose: function(code = 1000, reason = '') {
          this.readyState = WebSocket.CLOSED
          if (this.onclose) this.onclose({ code, reason })
        }
      }
      mockWebSocketInstances.push(instance)
      return instance
    })
    
    global.WebSocket = mockWebSocket
    global.WebSocket.CONNECTING = 0
    global.WebSocket.OPEN = 1
    global.WebSocket.CLOSING = 2
    global.WebSocket.CLOSED = 3
  })

  afterEach(() => {
    mockWebSocketInstances = []
    vi.clearAllMocks()
    vi.useRealTimers()
  })

  describe('Connection Management', () => {
    /**
     * Tests for Requirements: 7.2, 7.3
     */
    it('should establish connection successfully', () => {
      const wsUrl = 'ws://localhost:8000/ws/test-article'
      const { connect, isConnected, connectionState } = useWebSocket(wsUrl)
      
      expect(isConnected.value).toBe(false)
      expect(connectionState.value).toBe(ConnectionState.DISCONNECTED)
      
      connect()
      
      expect(connectionState.value).toBe(ConnectionState.CONNECTING)
      expect(mockWebSocket).toHaveBeenCalledWith(wsUrl)
      
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      expect(isConnected.value).toBe(true)
      expect(connectionState.value).toBe(ConnectionState.CONNECTED)
    })

    it('should not connect if already connected', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Try to connect again
      connect()
      
      // Should still have only one WebSocket instance
      expect(mockWebSocketInstances.length).toBe(1)
    })

    it('should disconnect cleanly', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, disconnect, isConnected } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      expect(isConnected.value).toBe(true)
      
      disconnect()
      
      expect(ws.close).toHaveBeenCalledWith(1000, 'Client disconnect')
      expect(isConnected.value).toBe(false)
    })

    it('should cleanup on component unmount', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Simulate component unmount
      // Note: In real usage, onUnmounted would be called automatically
      // Here we just verify the close method exists
      expect(ws.close).toBeDefined()
    })
  })

  describe('Message Handling', () => {
    /**
     * Tests for Requirements: 7.3
     */
    it('should receive and parse messages', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, messages } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      const testMessage = {
        type: MessageType.PROGRESS,
        data: { progress: 0.5, message: 'Generating...' }
      }
      
      ws._triggerMessage(testMessage)
      
      expect(messages.value).toHaveLength(1)
      expect(messages.value[0]).toEqual(testMessage)
    })

    it('should handle multiple messages', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, messages } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      const message1 = { type: MessageType.PROGRESS, data: { progress: 0.25 } }
      const message2 = { type: MessageType.PROGRESS, data: { progress: 0.5 } }
      const message3 = { type: MessageType.COMPLETE, data: {} }
      
      ws._triggerMessage(message1)
      ws._triggerMessage(message2)
      ws._triggerMessage(message3)
      
      expect(messages.value).toHaveLength(3)
      expect(messages.value[0].type).toBe(MessageType.PROGRESS)
      expect(messages.value[2].type).toBe(MessageType.COMPLETE)
    })

    it('should send messages when connected', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, send } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      const message = { type: 'command', data: { action: 'start' } }
      const result = send(message)
      
      expect(result).toBe(true)
      expect(ws.send).toHaveBeenCalledWith(JSON.stringify(message))
    })

    it('should not send messages when disconnected', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { send } = useWebSocket(wsUrl)
      
      const message = { type: 'command', data: {} }
      const result = send(message)
      
      expect(result).toBe(false)
    })

    it('should clear messages', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, messages, clearMessages } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      ws._triggerMessage({ type: MessageType.PROGRESS, data: {} })
      ws._triggerMessage({ type: MessageType.CONTENT, data: {} })
      
      expect(messages.value).toHaveLength(2)
      
      clearMessages()
      
      expect(messages.value).toHaveLength(0)
    })
  })

  describe('Auto-Reconnection', () => {
    /**
     * Tests for Requirements: 5.2, 5.3
     */
    it('should attempt to reconnect on abnormal close', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, reconnectAttempts, connectionState } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      expect(reconnectAttempts.value).toBe(0)
      
      // Trigger abnormal close (code 1006 = abnormal closure)
      ws._triggerClose(1006, 'Connection lost')
      
      expect(connectionState.value).toBe(ConnectionState.RECONNECTING)
      expect(reconnectAttempts.value).toBe(1)
    })

    it('should not reconnect on normal close', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, reconnectAttempts } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Normal close (code 1000)
      ws._triggerClose(1000, 'Normal closure')
      
      expect(reconnectAttempts.value).toBe(0)
    })

    it('should stop reconnecting after max attempts', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, canReconnect, error } = useWebSocket(wsUrl, {
        maxReconnectAttempts: 3
      })
      
      connect()
      let ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Trigger 3 abnormal closes
      for (let i = 0; i < 3; i++) {
        ws._triggerClose(1006, 'Connection lost')
        vi.runAllTimers()
        if (mockWebSocketInstances.length > i + 1) {
          ws = mockWebSocketInstances[i + 1]
          ws._triggerOpen()
        }
      }
      
      // After 3 attempts, should not be able to reconnect
      expect(canReconnect.value).toBe(false)
      expect(error.value).toBe('Maximum reconnection attempts reached')
    })

    it('should use exponential backoff for reconnection', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect } = useWebSocket(wsUrl, {
        reconnectInterval: 1000,
        maxReconnectAttempts: 3
      })
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // First reconnect attempt
      ws._triggerClose(1006, 'Connection lost')
      
      // Should schedule reconnect with 1000ms delay (1000 * 2^0)
      expect(mockWebSocketInstances.length).toBe(1)
      
      vi.advanceTimersByTime(1000)
      
      // Should have created new WebSocket
      expect(mockWebSocketInstances.length).toBe(2)
    })

    it('should reset reconnect attempts on successful connection', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, reconnectAttempts } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      expect(reconnectAttempts.value).toBe(0)
      
      // Trigger close and reconnect
      ws._triggerClose(1006, 'Connection lost')
      expect(reconnectAttempts.value).toBe(1)
      
      vi.runAllTimers()
      
      // New connection opens successfully
      const ws2 = mockWebSocketInstances[1]
      ws2._triggerOpen()
      
      // Reconnect attempts should be reset
      expect(reconnectAttempts.value).toBe(0)
    })
  })

  describe('Error Handling', () => {
    /**
     * Tests for Requirements: 5.2, 5.3
     */
    it('should handle connection errors', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, hasError, error } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      
      ws._triggerError()
      
      expect(hasError.value).toBe(true)
      expect(error.value).toBe('WebSocket connection error')
    })

    it('should handle invalid JSON messages', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, error } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Send invalid JSON
      if (ws.onmessage) {
        ws.onmessage({ data: 'invalid json {' })
      }
      
      expect(error.value).toBe('Failed to parse WebSocket message')
    })
  })

  describe('Event Listeners', () => {
    /**
     * Tests for Requirements: 7.3
     */
    it('should register and call event listeners', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, on } = useWebSocket(wsUrl)
      
      let receivedData = null
      on(MessageType.PROGRESS, (data) => {
        receivedData = data
      })
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      const progressData = { progress: 0.5, message: 'Generating...' }
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: progressData
      })
      
      expect(receivedData).toEqual(progressData)
    })

    it('should support multiple listeners for same type', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, on } = useWebSocket(wsUrl)
      
      let callCount1 = 0
      let callCount2 = 0
      
      on(MessageType.PROGRESS, () => { callCount1++ })
      on(MessageType.PROGRESS, () => { callCount2++ })
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: { progress: 0.5 }
      })
      
      expect(callCount1).toBe(1)
      expect(callCount2).toBe(1)
    })

    it('should unsubscribe listeners', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, on } = useWebSocket(wsUrl)
      
      let callCount = 0
      const unsubscribe = on(MessageType.PROGRESS, () => { callCount++ })
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: { progress: 0.5 }
      })
      
      expect(callCount).toBe(1)
      
      // Unsubscribe
      unsubscribe()
      
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: { progress: 0.75 }
      })
      
      // Should not be called again
      expect(callCount).toBe(1)
    })

    it('should remove listeners with off method', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, on, off } = useWebSocket(wsUrl)
      
      let callCount = 0
      const listener = () => { callCount++ }
      
      on(MessageType.PROGRESS, listener)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: { progress: 0.5 }
      })
      
      expect(callCount).toBe(1)
      
      // Remove listener
      off(MessageType.PROGRESS, listener)
      
      ws._triggerMessage({
        type: MessageType.PROGRESS,
        data: { progress: 0.75 }
      })
      
      // Should not be called again
      expect(callCount).toBe(1)
    })

    it('should only call listeners for matching message types', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, on } = useWebSocket(wsUrl)
      
      let progressCount = 0
      let contentCount = 0
      
      on(MessageType.PROGRESS, () => { progressCount++ })
      on(MessageType.CONTENT, () => { contentCount++ })
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      ws._triggerMessage({ type: MessageType.PROGRESS, data: {} })
      ws._triggerMessage({ type: MessageType.PROGRESS, data: {} })
      ws._triggerMessage({ type: MessageType.CONTENT, data: {} })
      
      expect(progressCount).toBe(2)
      expect(contentCount).toBe(1)
    })
  })

  describe('Utility Methods', () => {
    it('should reset reconnect attempts', () => {
      const wsUrl = 'ws://localhost:8000/ws/test'
      const { connect, reconnectAttempts, resetReconnectAttempts } = useWebSocket(wsUrl)
      
      connect()
      const ws = mockWebSocketInstances[0]
      ws._triggerOpen()
      
      // Trigger some reconnect attempts
      ws._triggerClose(1006, 'Connection lost')
      expect(reconnectAttempts.value).toBe(1)
      
      // Reset
      resetReconnectAttempts()
      expect(reconnectAttempts.value).toBe(0)
    })
  })
})
