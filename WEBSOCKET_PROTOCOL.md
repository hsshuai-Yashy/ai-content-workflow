# WebSocket Protocol Documentation

Complete WebSocket protocol documentation for real-time updates in the AI Content Workflow system.

## Overview

The WebSocket protocol enables real-time bidirectional communication between the client and server. It's used to stream content generation progress, results, and errors to the client in real-time.

## Connection

### Endpoint

```
ws://localhost:8000/api/ws/{client_id}
```

### Client ID

Each WebSocket connection requires a unique `client_id`. This ID is used to:
- Identify the client for message routing
- Support multiple concurrent connections
- Enable reconnection with the same ID

**Generating a Client ID**:
```javascript
const clientId = `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
```

### Connection Example

```javascript
const clientId = `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
const ws = new WebSocket(`ws://localhost:8000/api/ws/${clientId}`);

ws.onopen = () => {
  console.log('WebSocket connected');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  handleMessage(message);
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('WebSocket disconnected');
};
```

## Message Format

All WebSocket messages follow this JSON structure:

```json
{
  "type": "MESSAGE_TYPE",
  "data": {
    // Type-specific data
  }
}
```

## Message Types

### 1. PROGRESS

Sent by the server to indicate progress of a long-running operation.

**Direction**: Server → Client

**Structure**:
```json
{
  "type": "progress",
  "data": {
    "stage": "Description of current stage",
    "percentage": 33.3,
    "estimated_remaining": 120.5
  }
}
```

**Fields**:
- `stage` (string, required): Human-readable description of the current operation stage
- `percentage` (float, optional): Completion percentage (0-100)
- `estimated_remaining` (float, optional): Estimated remaining time in seconds

**Example**:
```json
{
  "type": "progress",
  "data": {
    "stage": "Generating content for section 2 of 5: Core Concepts",
    "percentage": 40.0,
    "estimated_remaining": 180.0
  }
}
```

**Use Cases**:
- Outline generation progress
- Content generation progress (per section)
- Content optimization progress

---

### 2. CONTENT

Sent by the server when new content is generated.

**Direction**: Server → Client

**Structure**:
```json
{
  "type": "content",
  "data": {
    "section_title": "Section name",
    "content": "Generated content text"
  }
}
```

**Fields**:
- `section_title` (string, required): Title of the section
- `content` (string, required): Generated content for the section

**Example**:
```json
{
  "type": "content",
  "data": {
    "section_title": "Introduction",
    "content": "Async programming in Python allows you to write concurrent code using the async/await syntax..."
  }
}
```

**Use Cases**:
- Streaming content generation results
- Real-time content preview

---

### 3. ERROR

Sent by the server when an error occurs during an operation.

**Direction**: Server → Client

**Structure**:
```json
{
  "type": "error",
  "data": {
    "error_type": "ErrorClassName",
    "message": "Human-readable error message",
    "suggestion": "Suggestion for resolving the error"
  }
}
```

**Fields**:
- `error_type` (string, required): Type/class of the error
- `message` (string, required): Human-readable error description
- `suggestion` (string, optional): Suggestion for resolving the error

**Example**:
```json
{
  "type": "error",
  "data": {
    "error_type": "AIProviderError",
    "message": "AI service is temporarily unavailable",
    "suggestion": "Please try again in a few moments"
  }
}
```

**Common Error Types**:
- `AIProviderError`: AI service error
- `StorageError`: Data storage error
- `ValidationError`: Invalid input data
- `ConfigurationError`: Configuration error
- `MessageError`: Invalid WebSocket message format

---

### 4. COMPLETE

Sent by the server when an operation completes successfully.

**Direction**: Server → Client

**Structure**:
```json
{
  "type": "complete",
  "data": {}
}
```

**Fields**: None (empty data object)

**Example**:
```json
{
  "type": "complete",
  "data": {}
}
```

**Use Cases**:
- Indicate outline generation completion
- Indicate content generation completion
- Indicate optimization completion

---

### 5. PING

Sent by the server to check connection health.

**Direction**: Server → Client

**Structure**:
```json
{
  "type": "ping",
  "data": {}
}
```

**Fields**: None (empty data object)

**Frequency**: Every 30 seconds

**Client Response**: Client should respond with a PONG message

**Example**:
```json
{
  "type": "ping",
  "data": {}
}
```

---

### 6. PONG

Sent by the client in response to a PING message, or by the server in response to a client PING.

**Direction**: Bidirectional (Client ↔ Server)

**Structure**:
```json
{
  "type": "pong",
  "data": {}
}
```

**Fields**: None (empty data object)

**Example**:
```json
{
  "type": "pong",
  "data": {}
}
```

---

## Connection Lifecycle

### 1. Connection Establishment

```
Client                          Server
  |                               |
  |--- WebSocket Handshake ------>|
  |<-- Connection Accepted -------|
  |                               |
  |    (Connection established)   |
```

### 2. Heartbeat (Keep-Alive)

```
Client                          Server
  |                               |
  |<---------- PING --------------|
  |----------- PONG ------------->|
  |                               |
  |    (Every 30 seconds)         |
```

### 3. Content Generation Flow

```
Client                          Server
  |                               |
  |-- POST /generate-content ---->|
  |   (with client_id)            |
  |                               |
  |<-------- PROGRESS ------------|
  |  "Generating section 1..."    |
  |                               |
  |<-------- CONTENT -------------|
  |  Section 1 content            |
  |                               |
  |<-------- PROGRESS ------------|
  |  "Generating section 2..."    |
  |                               |
  |<-------- CONTENT -------------|
  |  Section 2 content            |
  |                               |
  |<-------- COMPLETE ------------|
  |                               |
```

### 4. Error Handling

```
Client                          Server
  |                               |
  |-- POST /generate-content ---->|
  |   (with client_id)            |
  |                               |
  |<-------- PROGRESS ------------|
  |  "Generating content..."      |
  |                               |
  |<-------- ERROR ---------------|
  |  "AI service unavailable"     |
  |                               |
```

### 5. Disconnection

```
Client                          Server
  |                               |
  |------- Close Connection ----->|
  |<-- Close Acknowledgment ------|
  |                               |
  |    (Connection closed)        |
```

---

## Client Implementation

### Basic Client

```javascript
class WebSocketClient {
  constructor() {
    this.clientId = `client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect() {
    this.ws = new WebSocket(`ws://localhost:8000/api/ws/${this.clientId}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    };
    
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.handleReconnect();
    };
  }

  handleMessage(message) {
    switch (message.type) {
      case 'progress':
        this.onProgress(message.data);
        break;
      case 'content':
        this.onContent(message.data);
        break;
      case 'error':
        this.onError(message.data);
        break;
      case 'complete':
        this.onComplete();
        break;
      case 'ping':
        this.sendPong();
        break;
      case 'pong':
        // Server acknowledged our ping
        break;
      default:
        console.warn('Unknown message type:', message.type);
    }
  }

  sendPong() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type: 'pong', data: {} }));
    }
  }

  handleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
      console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);
      setTimeout(() => this.connect(), delay);
    } else {
      console.error('Max reconnection attempts reached');
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  // Override these methods in your implementation
  onProgress(data) {
    console.log('Progress:', data);
  }

  onContent(data) {
    console.log('Content:', data);
  }

  onError(data) {
    console.error('Error:', data);
  }

  onComplete() {
    console.log('Complete');
  }
}
```

### Vue.js Composable

```javascript
// useWebSocket.js
import { ref, onUnmounted } from 'vue';

export function useWebSocket() {
  const clientId = ref(`client_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`);
  const ws = ref(null);
  const isConnected = ref(false);
  const progress = ref(null);
  const error = ref(null);

  const connect = () => {
    ws.value = new WebSocket(`ws://localhost:8000/api/ws/${clientId.value}`);
    
    ws.value.onopen = () => {
      isConnected.value = true;
      console.log('WebSocket connected');
    };
    
    ws.value.onmessage = (event) => {
      const message = JSON.parse(event.data);
      
      switch (message.type) {
        case 'progress':
          progress.value = message.data;
          break;
        case 'content':
          // Emit event or update store
          break;
        case 'error':
          error.value = message.data;
          break;
        case 'complete':
          progress.value = null;
          break;
        case 'ping':
          ws.value.send(JSON.stringify({ type: 'pong', data: {} }));
          break;
      }
    };
    
    ws.value.onerror = (err) => {
      console.error('WebSocket error:', err);
    };
    
    ws.value.onclose = () => {
      isConnected.value = false;
      console.log('WebSocket disconnected');
    };
  };

  const disconnect = () => {
    if (ws.value) {
      ws.value.close();
      ws.value = null;
    }
  };

  onUnmounted(() => {
    disconnect();
  });

  return {
    clientId,
    isConnected,
    progress,
    error,
    connect,
    disconnect
  };
}
```

---

## Integration with API

To receive WebSocket updates during content generation, include the `client_id` query parameter in your API requests:

```javascript
const client = new WebSocketClient();
client.connect();

// Wait for connection
setTimeout(async () => {
  // Generate content with WebSocket updates
  const response = await fetch(
    `http://localhost:8000/api/articles/${articleId}/generate-content?client_id=${client.clientId}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ section_titles: null })
    }
  );
  
  const result = await response.json();
  console.log('Final result:', result);
}, 1000);
```

---

## Error Handling

### Connection Failures

If the WebSocket connection fails:
1. The API will continue to work normally
2. Operations will complete without real-time updates
3. The final result will still be returned via the HTTP response

This is called **graceful degradation** - the system continues to function even when WebSocket is unavailable.

### Message Parsing Errors

If the client sends an invalid message:
1. The server will send an ERROR message
2. The connection will remain open
3. The client can continue sending valid messages

### Server Errors

If an error occurs during content generation:
1. The server sends an ERROR message via WebSocket
2. The HTTP request returns an error response
3. The client should handle both the WebSocket error and HTTP error

---

## Best Practices

### 1. Always Handle Disconnections

```javascript
ws.onclose = () => {
  // Implement reconnection logic
  setTimeout(() => connect(), 5000);
};
```

### 2. Respond to Pings

```javascript
if (message.type === 'ping') {
  ws.send(JSON.stringify({ type: 'pong', data: {} }));
}
```

### 3. Implement Exponential Backoff

```javascript
const delay = Math.min(1000 * Math.pow(2, attempts), 30000);
setTimeout(() => reconnect(), delay);
```

### 4. Clean Up on Unmount

```javascript
// React
useEffect(() => {
  return () => ws.close();
}, []);

// Vue
onUnmounted(() => {
  ws.close();
});
```

### 5. Handle Both WebSocket and HTTP Responses

```javascript
// Start WebSocket updates
client.connect();

// Make HTTP request
const response = await fetch(url);

// Both will provide the final result
// WebSocket provides real-time updates
// HTTP provides the complete result
```

---

## Security Considerations

### Current Implementation

- No authentication required
- CORS protection via `CORS_ORIGINS` configuration
- Client ID is client-generated (not authenticated)

### Future Enhancements

- JWT-based authentication
- Rate limiting per client
- Message size limits
- Connection time limits

---

## Performance

### Message Frequency

- PING messages: Every 30 seconds
- PROGRESS messages: Per operation stage (typically 1-10 per operation)
- CONTENT messages: Per section (typically 3-10 per article)

### Connection Limits

- No hard limit on concurrent connections
- Each connection consumes minimal server resources
- Idle connections are kept alive with periodic pings

### Bandwidth

- Average message size: 100-500 bytes
- Content messages: 1-10 KB per section
- Total bandwidth per operation: 10-100 KB

---

## Troubleshooting

### Connection Refused

**Problem**: `WebSocket connection failed`

**Solutions**:
1. Verify server is running: `curl http://localhost:8000/api/health`
2. Check CORS configuration in `.env`
3. Verify WebSocket URL is correct
4. Check browser console for detailed errors

### Messages Not Received

**Problem**: WebSocket connected but no messages received

**Solutions**:
1. Verify `client_id` is included in API request
2. Check server logs for errors
3. Verify message handler is implemented correctly
4. Test with browser DevTools Network tab (WS filter)

### Frequent Disconnections

**Problem**: WebSocket disconnects frequently

**Solutions**:
1. Implement ping/pong handling
2. Check network stability
3. Verify firewall/proxy settings
4. Implement reconnection logic

---

## Testing

### Manual Testing with Browser Console

```javascript
// Connect
const ws = new WebSocket('ws://localhost:8000/api/ws/test_client');

// Listen for messages
ws.onmessage = (e) => console.log('Received:', JSON.parse(e.data));

// Send pong
ws.send(JSON.stringify({ type: 'pong', data: {} }));

// Close
ws.close();
```

### Testing with wscat

```bash
# Install wscat
npm install -g wscat

# Connect
wscat -c ws://localhost:8000/api/ws/test_client

# Send pong
{"type": "pong", "data": {}}
```

---

## References

- [WebSocket API (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)
- [RFC 6455 - The WebSocket Protocol](https://tools.ietf.org/html/rfc6455)
