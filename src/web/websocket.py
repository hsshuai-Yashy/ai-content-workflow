"""WebSocket protocol and connection management for real-time updates."""

from enum import Enum
from pydantic import BaseModel
from typing import Optional, Dict, Any
from fastapi import WebSocket
import structlog
import sys

logger = structlog.get_logger()


class MessageType(str, Enum):
    """WebSocket message types for different events."""
    PROGRESS = "progress"
    CONTENT = "content"
    ERROR = "error"
    COMPLETE = "complete"
    PING = "ping"
    PONG = "pong"


class WebSocketMessage(BaseModel):
    """Base WebSocket message structure."""
    type: MessageType
    data: Dict[str, Any]


class ProgressData(BaseModel):
    """Progress update data."""
    stage: str
    percentage: Optional[float] = None
    estimated_remaining: Optional[float] = None


class ContentData(BaseModel):
    """Content update data."""
    section_title: str
    content: str


class ErrorData(BaseModel):
    """Error message data."""
    error_type: str
    message: str
    suggestion: Optional[str] = None


class WebSocketManager:
    """Manages WebSocket connections and message broadcasting."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, client_id: str, websocket: WebSocket):
        """Accept and register a new WebSocket connection.
        
        Args:
            client_id: Unique identifier for the client
            websocket: WebSocket connection instance
        """
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info("websocket_connected", client_id=client_id)
    
    def disconnect(self, client_id: str):
        """Remove a WebSocket connection.
        
        Args:
            client_id: Unique identifier for the client
        """
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info("websocket_disconnected", client_id=client_id)
    
    async def send_message(self, client_id: str, message: WebSocketMessage):
        """Send a message to a specific client.
        
        This method includes graceful degradation - if sending fails, it logs
        the error and disconnects the client, but doesn't raise an exception.
        
        Args:
            client_id: Unique identifier for the client
            message: WebSocket message to send
            
        Requirements:
            - 10.1: Fall back gracefully when WebSocket fails
            - 10.2: Continue operation when real-time preview fails
            - 10.5: Log degraded operation modes
        """
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            try:
                await websocket.send_json(message.model_dump())
            except Exception as e:
                # WebSocket send failed - log degraded mode and disconnect
                try:
                    logger.warning(
                        "degraded_operation_mode",
                        subsystem="websocket",
                        client_id=client_id,
                        error=str(e),
                        message="WebSocket send failed, client will be disconnected"
                    )
                except Exception:
                    # Logging also failed, print to stderr
                    try:
                        print(
                            f"WARNING: WebSocket send failed for client {client_id}: {e}. "
                            f"Client will be disconnected. Operation continuing without real-time updates.",
                            file=sys.stderr
                        )
                    except Exception:
                        # Even stderr failed, but we continue anyway
                        pass
                
                # Disconnect the failed client
                self.disconnect(client_id)
    
    async def send_progress(self, client_id: str, stage: str, percentage: Optional[float] = None):
        """Send a progress update.
        
        Args:
            client_id: Unique identifier for the client
            stage: Description of the current operation stage
            percentage: Optional completion percentage (0-100)
        """
        message = WebSocketMessage(
            type=MessageType.PROGRESS,
            data=ProgressData(stage=stage, percentage=percentage).model_dump()
        )
        await self.send_message(client_id, message)
    
    async def send_content(self, client_id: str, section_title: str, content: str):
        """Send generated content.
        
        Args:
            client_id: Unique identifier for the client
            section_title: Title of the content section
            content: Generated content text
        """
        message = WebSocketMessage(
            type=MessageType.CONTENT,
            data=ContentData(section_title=section_title, content=content).model_dump()
        )
        await self.send_message(client_id, message)
    
    async def send_error(self, client_id: str, error_type: str, error_message: str, suggestion: Optional[str] = None):
        """Send an error message.
        
        Args:
            client_id: Unique identifier for the client
            error_type: Type of error that occurred
            error_message: User-friendly error description
            suggestion: Optional suggestion for resolving the error
        """
        message = WebSocketMessage(
            type=MessageType.ERROR,
            data=ErrorData(error_type=error_type, message=error_message, suggestion=suggestion).model_dump()
        )
        await self.send_message(client_id, message)
    
    async def send_complete(self, client_id: str):
        """Send a completion notification.
        
        Args:
            client_id: Unique identifier for the client
        """
        message = WebSocketMessage(
            type=MessageType.COMPLETE,
            data={}
        )
        await self.send_message(client_id, message)


# Global WebSocket manager instance
ws_manager = WebSocketManager()
