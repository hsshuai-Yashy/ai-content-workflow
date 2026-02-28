"""WebSocket endpoint for real-time updates."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
import structlog
from src.web.websocket import ws_manager, MessageType, WebSocketMessage
import asyncio

logger = structlog.get_logger()

router = APIRouter()


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time updates.
    
    Handles WebSocket connections for a specific client, managing:
    - Connection establishment and registration
    - Ping/pong for connection health checks
    - Message routing
    - Graceful disconnection
    - Reconnection support
    
    Args:
        websocket: WebSocket connection instance
        client_id: Unique identifier for the client
    """
    # Connect the client
    await ws_manager.connect(client_id, websocket)
    
    # Track last ping time for health checks
    last_ping_time = asyncio.get_event_loop().time()
    ping_interval = 30  # seconds
    
    try:
        # Start ping/pong task for connection health
        async def send_pings():
            """Send periodic pings to keep connection alive."""
            nonlocal last_ping_time
            while True:
                await asyncio.sleep(ping_interval)
                try:
                    ping_message = WebSocketMessage(
                        type=MessageType.PING,
                        data={}
                    )
                    await websocket.send_json(ping_message.model_dump())
                    last_ping_time = asyncio.get_event_loop().time()
                    logger.debug("websocket_ping_sent", client_id=client_id)
                except Exception as e:
                    logger.error("websocket_ping_failed", client_id=client_id, error=str(e))
                    break
        
        # Start ping task
        ping_task = asyncio.create_task(send_pings())
        
        # Listen for incoming messages
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_json()
                
                # Parse message
                message = WebSocketMessage(**data)
                
                # Handle different message types
                if message.type == MessageType.PONG:
                    # Client responded to ping
                    logger.debug("websocket_pong_received", client_id=client_id)
                    last_ping_time = asyncio.get_event_loop().time()
                
                elif message.type == MessageType.PING:
                    # Client sent ping, respond with pong
                    pong_message = WebSocketMessage(
                        type=MessageType.PONG,
                        data={}
                    )
                    await websocket.send_json(pong_message.model_dump())
                    logger.debug("websocket_pong_sent", client_id=client_id)
                
                else:
                    # Log other message types (for future extensibility)
                    logger.info(
                        "websocket_message_received",
                        client_id=client_id,
                        message_type=message.type
                    )
            
            except WebSocketDisconnect:
                # Client disconnected normally
                logger.info("websocket_client_disconnected", client_id=client_id)
                break
            
            except Exception as e:
                # Error parsing or handling message
                logger.error(
                    "websocket_message_error",
                    client_id=client_id,
                    error=str(e)
                )
                # Send error message to client
                try:
                    error_message = WebSocketMessage(
                        type=MessageType.ERROR,
                        data={
                            "error_type": "MessageError",
                            "message": "Invalid message format",
                            "suggestion": "Please check the message structure"
                        }
                    )
                    await websocket.send_json(error_message.model_dump())
                except:
                    # If we can't send error, just break
                    break
    
    except WebSocketDisconnect:
        # Client disconnected normally
        logger.info("websocket_client_disconnected", client_id=client_id)
    
    except ConnectionResetError:
        # Windows-specific: Remote host forcibly closed connection
        # This is normal when client disconnects abruptly
        logger.info("websocket_connection_reset", client_id=client_id)
    
    except Exception as e:
        # Unexpected error in connection handling
        logger.error(
            "websocket_connection_error",
            client_id=client_id,
            error=str(e),
            exc_info=True
        )
    
    finally:
        # Clean up: cancel ping task and disconnect
        if 'ping_task' in locals():
            ping_task.cancel()
            try:
                await ping_task
            except asyncio.CancelledError:
                pass
        
        # Disconnect the client
        ws_manager.disconnect(client_id)
        
        # Close the WebSocket connection gracefully
        try:
            await websocket.close(code=status.WS_1000_NORMAL_CLOSURE)
            logger.info("websocket_closed_gracefully", client_id=client_id)
        except RuntimeError as e:
            # Ignore "Unexpected ASGI message" errors - connection already closed
            if "Unexpected ASGI message" in str(e):
                logger.debug("websocket_already_closed", client_id=client_id)
            else:
                logger.warning("websocket_close_failed", client_id=client_id, error=str(e))
        except ConnectionResetError:
            # Windows-specific: Remote host forcibly closed connection
            # This is normal when client disconnects abruptly
            logger.debug("websocket_connection_reset", client_id=client_id)
        except Exception as e:
            # Log other unexpected errors
            logger.warning("websocket_close_failed", client_id=client_id, error=str(e))
