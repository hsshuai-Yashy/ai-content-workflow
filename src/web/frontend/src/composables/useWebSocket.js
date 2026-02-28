import { ref, onUnmounted, computed } from 'vue'

/**
 * WebSocket Connection States
 */
export const ConnectionState = {
  DISCONNECTED: 'disconnected',
  CONNECTING: 'connecting',
  CONNECTED: 'connected',
  RECONNECTING: 'reconnecting',
  ERROR: 'error'
}

/**
 * WebSocket Message Types
 */
export const MessageType = {
  PROGRESS: 'progress',
  CONTENT: 'content',
  ERROR: 'error',
  COMPLETE: 'complete',
  PING: 'ping',
  PONG: 'pong'
}

/**
 * Composable for WebSocket connection management
 * 
 * Features:
 * - Connection state management (connecting, connected, disconnected, error)
 * - Auto-reconnection with exponential backoff
 * - Message type handling (PROGRESS, CONTENT, ERROR, COMPLETE, PING, PONG)
 * - Event listeners for different message types
 * - Graceful disconnection
 * 
 * @param {string} url - WebSocket URL
 * @param {Object} options - Configuration options
 * @param {number} options.maxReconnectAttempts - Maximum reconnection attempts (default: 3)
 * @param {number} options.reconnectInterval - Initial reconnection interval in ms (default: 1000)
 * @param {number} options.maxReconnectInterval - Maximum reconnection interval in ms (default: 30000)
 * @param {number} options.pingInterval - Ping interval in ms (default: 30000)
 * @returns {Object} WebSocket state and methods
 * 
 * Validates Requirements: 5.2, 5.3
 */
export function useWebSocket(url, options = {}) {
  const {
    maxReconnectAttempts = 3,
    reconnectInterval = 1000,
    maxReconnectInterval = 30000,
    pingInterval = 30000
  } = options

  // State
  const ws = ref(null)
  const connectionState = ref(ConnectionState.DISCONNECTED)
  const messages = ref([])
  const error = ref(null)
  const reconnectAttempts = ref(0)
  
  // Timers
  let reconnectTimer = null
  let pingTimer = null
  
  // Event listeners
  const eventListeners = {
    [MessageType.PROGRESS]: [],
    [MessageType.CONTENT]: [],
    [MessageType.ERROR]: [],
    [MessageType.COMPLETE]: [],
    [MessageType.PING]: [],
    [MessageType.PONG]: []
  }

  // Computed properties
  const isConnected = computed(() => connectionState.value === ConnectionState.CONNECTED)
  const isConnecting = computed(() => 
    connectionState.value === ConnectionState.CONNECTING || 
    connectionState.value === ConnectionState.RECONNECTING
  )
  const isDisconnected = computed(() => connectionState.value === ConnectionState.DISCONNECTED)
  const hasError = computed(() => connectionState.value === ConnectionState.ERROR)
  const canReconnect = computed(() => reconnectAttempts.value < maxReconnectAttempts)

  /**
   * Calculate exponential backoff delay
   * @returns {number} Delay in milliseconds
   */
  const getReconnectDelay = () => {
    const delay = reconnectInterval * Math.pow(2, reconnectAttempts.value)
    return Math.min(delay, maxReconnectInterval)
  }

  /**
   * Start ping timer to keep connection alive
   */
  const startPingTimer = () => {
    stopPingTimer()
    pingTimer = setInterval(() => {
      if (isConnected.value) {
        send({ type: MessageType.PING })
      }
    }, pingInterval)
  }

  /**
   * Stop ping timer
   */
  const stopPingTimer = () => {
    if (pingTimer) {
      clearInterval(pingTimer)
      pingTimer = null
    }
  }

  /**
   * Emit event to registered listeners
   * @param {string} type - Message type
   * @param {Object} data - Message data
   */
  const emitEvent = (type, data) => {
    const listeners = eventListeners[type] || []
    listeners.forEach(listener => {
      try {
        listener(data)
      } catch (err) {
        console.error(`Error in ${type} event listener:`, err)
      }
    })
  }

  /**
   * Handle incoming WebSocket message
   * @param {MessageEvent} event - WebSocket message event
   */
  const handleMessage = (event) => {
    try {
      const message = JSON.parse(event.data)
      
      // Validate message format
      if (!message.type) {
        console.warn('[WebSocket] Message missing type field:', message)
        // Emit error event for invalid message format
        emitEvent(MessageType.ERROR, {
          error_type: 'MessageError',
          message: 'Invalid message format',
          suggestion: 'Please check the message structure',
          raw_message: message
        })
        return
      }
      
      // Store message in history
      messages.value.push(message)
      
      // Emit event to type-specific listeners
      if (message.type && eventListeners[message.type]) {
        emitEvent(message.type, message.data || message)
      }
      
      // Handle PONG response
      if (message.type === MessageType.PONG) {
        console.log('[WebSocket] Received PONG')
      }
      
      if (import.meta.env.DEV) {
        console.log('[WebSocket Message]', message.type, message.data)
      }
    } catch (err) {
      console.error('[WebSocket] Failed to parse message:', err)
      console.error('[WebSocket] Raw data:', event.data)
      error.value = 'Failed to parse WebSocket message'
      
      // Emit error event for parse failure
      emitEvent(MessageType.ERROR, {
        error_type: 'ParseError',
        message: 'Failed to parse WebSocket message',
        suggestion: 'Check server message format',
        parse_error: err.message
      })
    }
  }

  /**
   * Handle WebSocket connection open
   */
  const handleOpen = () => {
    connectionState.value = ConnectionState.CONNECTED
    error.value = null
    reconnectAttempts.value = 0
    
    // Start ping timer to keep connection alive
    startPingTimer()
    
    console.log('[WebSocket] Connected to', url)
  }

  /**
   * Handle WebSocket error
   * @param {Event} event - Error event
   */
  const handleError = (event) => {
    connectionState.value = ConnectionState.ERROR
    error.value = 'WebSocket connection error'
    console.error('[WebSocket] Error:', event)
  }

  /**
   * Handle WebSocket connection close
   * @param {CloseEvent} event - Close event
   */
  const handleClose = (event) => {
    stopPingTimer()
    
    const wasConnected = connectionState.value === ConnectionState.CONNECTED
    connectionState.value = ConnectionState.DISCONNECTED
    
    console.log('[WebSocket] Closed:', event.code, event.reason)
    
    // Attempt to reconnect if not a normal closure and we haven't exceeded max attempts
    const shouldReconnect = event.code !== 1000 && // Not normal closure
                           event.code !== 1001 && // Not going away
                           canReconnect.value &&
                           wasConnected // Only reconnect if we were previously connected
    
    if (shouldReconnect) {
      reconnectAttempts.value++
      const delay = getReconnectDelay()
      
      connectionState.value = ConnectionState.RECONNECTING
      console.log(`[WebSocket] Reconnecting in ${delay}ms (attempt ${reconnectAttempts.value}/${maxReconnectAttempts})`)
      
      reconnectTimer = setTimeout(() => {
        connect()
      }, delay)
    } else if (reconnectAttempts.value >= maxReconnectAttempts) {
      error.value = 'Maximum reconnection attempts reached'
      console.error('[WebSocket] Max reconnection attempts reached')
    }
  }

  /**
   * Connect to WebSocket server
   */
  const connect = () => {
    // Clear any existing reconnect timer
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    
    // Don't connect if already connected or connecting
    if (isConnected.value || isConnecting.value) {
      console.warn('[WebSocket] Already connected or connecting')
      return
    }
    
    try {
      connectionState.value = reconnectAttempts.value > 0 
        ? ConnectionState.RECONNECTING 
        : ConnectionState.CONNECTING
      
      error.value = null
      
      // Create WebSocket connection
      ws.value = new WebSocket(url)
      
      // Set up event handlers
      ws.value.onopen = handleOpen
      ws.value.onmessage = handleMessage
      ws.value.onerror = handleError
      ws.value.onclose = handleClose
      
      console.log('[WebSocket] Connecting to', url)
    } catch (err) {
      connectionState.value = ConnectionState.ERROR
      error.value = 'Failed to create WebSocket connection'
      console.error('[WebSocket] Connection error:', err)
    }
  }

  /**
   * Disconnect from WebSocket server
   * @param {number} code - Close code (default: 1000 for normal closure)
   * @param {string} reason - Close reason
   */
  const disconnect = (code = 1000, reason = 'Client disconnect') => {
    // Clear timers
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    stopPingTimer()
    
    // Reset reconnect attempts to prevent auto-reconnect
    reconnectAttempts.value = maxReconnectAttempts
    
    // Close WebSocket connection
    if (ws.value) {
      try {
        ws.value.close(code, reason)
      } catch (err) {
        console.error('[WebSocket] Error during disconnect:', err)
      }
      ws.value = null
    }
    
    connectionState.value = ConnectionState.DISCONNECTED
    console.log('[WebSocket] Disconnected')
  }

  /**
   * Send a message through WebSocket
   * @param {Object} message - Message to send
   * @returns {boolean} True if message was sent successfully
   */
  const send = (message) => {
    if (!ws.value || !isConnected.value) {
      console.warn('[WebSocket] Cannot send message: not connected')
      return false
    }
    
    try {
      const payload = typeof message === 'string' ? message : JSON.stringify(message)
      ws.value.send(payload)
      
      if (import.meta.env.DEV && message.type !== MessageType.PING) {
        console.log('[WebSocket] Sent:', message)
      }
      
      return true
    } catch (err) {
      console.error('[WebSocket] Failed to send message:', err)
      error.value = 'Failed to send message'
      return false
    }
  }

  /**
   * Register an event listener for a specific message type
   * @param {string} type - Message type (from MessageType enum)
   * @param {Function} callback - Callback function to handle the message
   * @returns {Function} Unsubscribe function
   */
  const on = (type, callback) => {
    if (!eventListeners[type]) {
      console.warn(`[WebSocket] Unknown message type: ${type}`)
      return () => {}
    }
    
    eventListeners[type].push(callback)
    
    // Return unsubscribe function
    return () => {
      const index = eventListeners[type].indexOf(callback)
      if (index > -1) {
        eventListeners[type].splice(index, 1)
      }
    }
  }

  /**
   * Remove an event listener
   * @param {string} type - Message type
   * @param {Function} callback - Callback function to remove
   */
  const off = (type, callback) => {
    if (!eventListeners[type]) {
      return
    }
    
    const index = eventListeners[type].indexOf(callback)
    if (index > -1) {
      eventListeners[type].splice(index, 1)
    }
  }

  /**
   * Clear all received messages
   */
  const clearMessages = () => {
    messages.value = []
  }

  /**
   * Reset reconnection attempts (useful for manual reconnect)
   */
  const resetReconnectAttempts = () => {
    reconnectAttempts.value = 0
  }

  // Cleanup on component unmount
  onUnmounted(() => {
    disconnect()
  })

  return {
    // Connection methods
    connect,
    disconnect,
    send,
    
    // Event handling
    on,
    off,
    
    // Utility methods
    clearMessages,
    resetReconnectAttempts,
    
    // State (read-only)
    connectionState: computed(() => connectionState.value),
    isConnected,
    isConnecting,
    isDisconnected,
    hasError,
    canReconnect,
    messages: computed(() => messages.value),
    error: computed(() => error.value),
    reconnectAttempts: computed(() => reconnectAttempts.value)
  }
}
