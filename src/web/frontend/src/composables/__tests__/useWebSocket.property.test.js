import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { useWebSocket, MessageType, ConnectionState } from '../useWebSocket'
import fc from 'fast-check'

describe('useWebSocket - Property Tests', () => {
  let mockWebSocket
  let mockWebSocketInstances = []

  beforeEach(() => {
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
  })

  describe('Property 5: WebSocket message parsing', () => {
    /**
     * **Validates: Requirements 7.3**
     * 
     * For any valid WebSocket message received, parsing then re-serializing 
     * should produce an equivalent message structure.
     */
    it('should parse and handle messages correctly', () => {
      fc.assert(
        fc.property(
          fc.record({
            type: fc.constantFrom(
              MessageType.PROGRESS,
              MessageType.CONTENT,
              MessageType.ERROR,
              MessageType.COMPLETE
            ),
            data: fc.record({
              progress: fc.option(fc.double({ min: 0, max: 1 }), { nil: undefined }),
              message: fc.option(fc.string(), { nil: undefined }),
              section: fc.option(fc.string(), { nil: undefined }),
              content: fc.option(fc.string(), { nil: undefined })
            })
          }),
          (message) => {
            const wsUrl = 'ws://localhost:8000/ws/test'
            const { connect, messages } = useWebSocket(wsUrl)
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send message
            ws._triggerMessage(message)
            
            // Verify message was stored
            expect(messages.value.length).toBeGreaterThan(0)
            const receivedMessage = messages.value[messages.value.length - 1]
            
            // Verify message structure is preserved
            expect(receivedMessage.type).toBe(message.type)
            if (message.data) {
              expect(receivedMessage.data).toBeDefined()
            }
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should handle progress messages with various values', () => {
      fc.assert(
        fc.property(
          fc.double({ min: 0, max: 1 }),
          fc.string({ minLength: 1, maxLength: 200 }),
          fc.option(fc.string(), { nil: undefined }),
          (progress, message, section) => {
            const wsUrl = 'ws://localhost:8000/ws/test'
            const { connect, on } = useWebSocket(wsUrl)
            
            let receivedData = null
            on(MessageType.PROGRESS, (data) => {
              receivedData = data
            })
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send progress message
            const progressMessage = {
              type: MessageType.PROGRESS,
              data: { progress, message, section }
            }
            ws._triggerMessage(progressMessage)
            
            // Verify data was received
            expect(receivedData).toBeDefined()
            expect(receivedData.progress).toBe(progress)
            expect(receivedData.message).toBe(message)
            if (section !== undefined) {
              expect(receivedData.section).toBe(section)
            }
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should handle multiple message types', () => {
      fc.assert(
        fc.property(
          fc.array(
            fc.record({
              type: fc.constantFrom(
                MessageType.PROGRESS,
                MessageType.CONTENT,
                MessageType.COMPLETE
              ),
              data: fc.object()
            }),
            { minLength: 1, maxLength: 10 }
          ),
          (messageList) => {
            const wsUrl = 'ws://localhost:8000/ws/test'
            const { connect, messages } = useWebSocket(wsUrl)
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send all messages
            messageList.forEach(msg => ws._triggerMessage(msg))
            
            // Verify all messages were stored
            expect(messages.value.length).toBe(messageList.length)
            
            // Verify message types are preserved
            messageList.forEach((msg, index) => {
              expect(messages.value[index].type).toBe(msg.type)
            })
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('Property 6: WebSocket connection establishment', () => {
    /**
     * **Validates: Requirements 7.2**
     * 
     * For any valid article_id, calling useWebSocket composable should 
     * successfully establish a WebSocket connection.
     */
    it('should establish connection with valid URL', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          (articleId) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, isConnected, connectionState } = useWebSocket(wsUrl)
            
            // Initially disconnected
            expect(isConnected.value).toBe(false)
            expect(connectionState.value).toBe(ConnectionState.DISCONNECTED)
            
            // Connect
            connect()
            
            // Should be connecting
            expect(connectionState.value).toBe(ConnectionState.CONNECTING)
            
            // Trigger open event
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Should be connected
            expect(isConnected.value).toBe(true)
            expect(connectionState.value).toBe(ConnectionState.CONNECTED)
            
            // Verify WebSocket was created with correct URL
            expect(mockWebSocket).toHaveBeenCalledWith(wsUrl)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should handle connection with different protocols', () => {
      fc.assert(
        fc.property(
          fc.constantFrom('ws', 'wss'),
          fc.string({ minLength: 5, maxLength: 20 }),
          fc.uuid(),
          (protocol, host, articleId) => {
            const wsUrl = `${protocol}://${host}/ws/${articleId}`
            const { connect } = useWebSocket(wsUrl)
            
            connect()
            
            // Verify WebSocket was created
            expect(mockWebSocket).toHaveBeenCalledWith(wsUrl)
            expect(mockWebSocketInstances.length).toBe(1)
          }
        ),
        { numRuns: 50 }
      )
    })

    it('should maintain connection state through lifecycle', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          (articleId) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, disconnect, connectionState, isConnected } = useWebSocket(wsUrl)
            
            // Start disconnected
            expect(connectionState.value).toBe(ConnectionState.DISCONNECTED)
            
            // Connect
            connect()
            expect(connectionState.value).toBe(ConnectionState.CONNECTING)
            
            // Open connection
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            expect(connectionState.value).toBe(ConnectionState.CONNECTED)
            expect(isConnected.value).toBe(true)
            
            // Disconnect
            disconnect()
            expect(connectionState.value).toBe(ConnectionState.DISCONNECTED)
            expect(isConnected.value).toBe(false)
          }
        ),
        { numRuns: 100 }
      )
    })
  })

  describe('Property: WebSocket reconnection behavior', () => {
    /**
     * **Validates: Requirements 5.2, 5.3**
     * 
     * For any connection loss, the WebSocket should attempt to reconnect
     * up to 3 times with exponential backoff.
     */
    it('should attempt reconnection on unexpected close', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.integer({ min: 1006, max: 1015 }), // Abnormal close codes
          (articleId, closeCode) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, canReconnect, reconnectAttempts } = useWebSocket(wsUrl)
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Initially can reconnect
            expect(canReconnect.value).toBe(true)
            expect(reconnectAttempts.value).toBe(0)
            
            // Trigger abnormal close
            ws._triggerClose(closeCode, 'Connection lost')
            
            // Should attempt to reconnect
            expect(reconnectAttempts.value).toBeGreaterThan(0)
          }
        ),
        { numRuns: 50 }
      )
    })

    it('should not reconnect on normal close', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          (articleId) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, disconnect, reconnectAttempts } = useWebSocket(wsUrl)
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Normal disconnect
            disconnect()
            
            // Should not attempt reconnection
            expect(reconnectAttempts.value).toBe(3) // Set to max to prevent reconnect
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('Property: WebSocket message sending', () => {
    /**
     * For any message sent through the WebSocket, it should be properly
     * serialized and sent if the connection is open.
     */
    it('should send messages when connected', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.record({
            type: fc.constantFrom('command', 'request', 'ping'),
            data: fc.object()
          }),
          (articleId, message) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, send } = useWebSocket(wsUrl)
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send message
            const result = send(message)
            
            // Should succeed
            expect(result).toBe(true)
            expect(ws.send).toHaveBeenCalledWith(JSON.stringify(message))
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should not send messages when disconnected', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.object(),
          (articleId, message) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { send } = useWebSocket(wsUrl)
            
            // Try to send without connecting
            const result = send(message)
            
            // Should fail
            expect(result).toBe(false)
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('Property: Event listener management', () => {
    /**
     * For any event listener registered, it should receive messages
     * of the specified type and be removable.
     */
    it('should call listeners for matching message types', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.constantFrom(
            MessageType.PROGRESS,
            MessageType.CONTENT,
            MessageType.COMPLETE
          ),
          fc.object(),
          (articleId, messageType, data) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, on } = useWebSocket(wsUrl)
            
            let callCount = 0
            let receivedData = null
            
            on(messageType, (data) => {
              callCount++
              receivedData = data
            })
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send matching message
            ws._triggerMessage({ type: messageType, data })
            
            // Listener should be called
            expect(callCount).toBe(1)
            expect(receivedData).toBeDefined()
          }
        ),
        { numRuns: 100 }
      )
    })

    it('should support multiple listeners for same type', () => {
      fc.assert(
        fc.property(
          fc.uuid(),
          fc.integer({ min: 2, max: 5 }),
          (articleId, listenerCount) => {
            const wsUrl = `ws://localhost:8000/ws/${articleId}`
            const { connect, on } = useWebSocket(wsUrl)
            
            const callCounts = Array(listenerCount).fill(0)
            
            // Register multiple listeners
            for (let i = 0; i < listenerCount; i++) {
              on(MessageType.PROGRESS, () => {
                callCounts[i]++
              })
            }
            
            connect()
            const ws = mockWebSocketInstances[0]
            ws._triggerOpen()
            
            // Send message
            ws._triggerMessage({
              type: MessageType.PROGRESS,
              data: { progress: 0.5, message: 'test' }
            })
            
            // All listeners should be called
            callCounts.forEach(count => {
              expect(count).toBe(1)
            })
          }
        ),
        { numRuns: 50 }
      )
    })
  })
})
