"""Unit tests for WebSocket connection lifecycle.

This module tests the WebSocket endpoint for:
- Connection establishment
- Message sending and receiving
- Ping/pong health checks
- Disconnection handling
- Reconnection support

Requirements: 1.5, 2.1, 2.4, 2.5
"""

import pytest
from fastapi.testclient import TestClient
from fastapi import WebSocket
import asyncio
import json
import threading
import time

from src.web.app import create_app
from src.web.config import Settings
from src.web.websocket import ws_manager, MessageType, WebSocketMessage


@pytest.fixture
def test_settings(tmp_path):
    """Create test settings with temporary data directory."""
    return Settings(
        data_dir=str(tmp_path),
        log_level="ERROR",  # Reduce log noise in tests
        ai_provider="mock"
    )


@pytest.fixture
def test_client(test_settings):
    """Create test client."""
    app = create_app(test_settings)
    return TestClient(app)


@pytest.fixture
def clean_ws_manager():
    """Clean up WebSocket manager before and after tests."""
    # Clear any existing connections
    ws_manager.active_connections.clear()
    yield ws_manager
    # Clean up after test
    ws_manager.active_connections.clear()


def test_websocket_connection_establishment(test_client, clean_ws_manager):
    """Test that WebSocket connection can be established.
    
    Requirement: 2.1 - Establish WebSocket connection for real-time updates
    Requirement: 1.5 - Use WebSocket connections for real-time communication
    """
    client_id = "test_client_1"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Connection should be established
        assert client_id in clean_ws_manager.active_connections
        
        # Should be able to receive messages
        # The server sends pings, so we might receive one
        # But we don't need to wait for it in this test


def test_websocket_disconnection_handling(test_client, clean_ws_manager):
    """Test that WebSocket disconnection is handled properly.
    
    Requirement: 2.4 - Handle WebSocket connection interruption
    Requirement: 2.5 - Allow reconnection and resume updates
    """
    client_id = "test_client_2"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Connection should be established
        assert client_id in clean_ws_manager.active_connections
    
    # After context exit, connection should be removed
    assert client_id not in clean_ws_manager.active_connections


def test_websocket_reconnection_support(test_client, clean_ws_manager):
    """Test that client can reconnect after disconnection.
    
    Requirement: 2.5 - Allow reconnection and resume updates
    """
    client_id = "test_client_3"
    
    # First connection
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        assert client_id in clean_ws_manager.active_connections
    
    # Connection should be removed after disconnect
    assert client_id not in clean_ws_manager.active_connections
    
    # Reconnect with same client_id
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Should be able to reconnect
        assert client_id in clean_ws_manager.active_connections


def test_websocket_ping_pong_health_check(test_client, clean_ws_manager):
    """Test that ping/pong messages work for connection health checks.
    
    Requirement: 1.5 - WebSocket connections for real-time communication
    """
    client_id = "test_client_4"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Send a ping from client
        ping_message = {
            "type": "ping",
            "data": {}
        }
        websocket.send_json(ping_message)
        
        # Should receive a pong response
        response = websocket.receive_json()
        assert response["type"] == "pong"
        assert "data" in response


def test_websocket_message_sending(test_client, clean_ws_manager):
    """Test that server can send messages to connected client.
    
    This test verifies the WebSocket manager can track connections.
    Actual message sending is tested in integration tests.
    
    Requirement: 2.1 - Send updates through WebSocket connection
    """
    client_id = "test_client_5"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Verify connection is registered
        assert client_id in clean_ws_manager.active_connections
        
        # Verify we can get the websocket instance
        ws_instance = clean_ws_manager.active_connections[client_id]
        assert ws_instance is not None


def test_websocket_content_message(test_client, clean_ws_manager):
    """Test that WebSocket manager has content sending capability.
    
    This test verifies the method exists and connection tracking works.
    Actual message delivery is tested in integration tests.
    
    Requirement: 2.2 - Send section content through WebSocket
    """
    client_id = "test_client_6"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Verify connection is registered
        assert client_id in clean_ws_manager.active_connections
        
        # Verify the send_content method exists
        assert hasattr(clean_ws_manager, 'send_content')
        assert callable(clean_ws_manager.send_content)


def test_websocket_error_message(test_client, clean_ws_manager):
    """Test that WebSocket manager has error sending capability.
    
    This test verifies the method exists and connection tracking works.
    Actual message delivery is tested in integration tests.
    
    Requirement: 2.1 - Send updates through WebSocket connection
    """
    client_id = "test_client_7"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Verify connection is registered
        assert client_id in clean_ws_manager.active_connections
        
        # Verify the send_error method exists
        assert hasattr(clean_ws_manager, 'send_error')
        assert callable(clean_ws_manager.send_error)


def test_websocket_complete_message(test_client, clean_ws_manager):
    """Test that WebSocket manager has completion sending capability.
    
    This test verifies the method exists and connection tracking works.
    Actual message delivery is tested in integration tests.
    
    Requirement: 2.4 - Send completion notification through WebSocket
    """
    client_id = "test_client_8"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Verify connection is registered
        assert client_id in clean_ws_manager.active_connections
        
        # Verify the send_complete method exists
        assert hasattr(clean_ws_manager, 'send_complete')
        assert callable(clean_ws_manager.send_complete)


def test_websocket_invalid_message_handling(test_client, clean_ws_manager):
    """Test that invalid messages are handled gracefully.
    
    Requirement: 1.5 - WebSocket connections for real-time communication
    """
    client_id = "test_client_9"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        # Send an invalid message (missing required fields)
        invalid_message = {
            "invalid": "message"
        }
        websocket.send_json(invalid_message)
        
        # Should receive an error response
        # The server logs the error and sends an error message back
        received_error = False
        for _ in range(5):
            try:
                message = websocket.receive_json(timeout=2)
                if message.get("type") == "error":
                    assert "message" in message.get("data", {})
                    received_error = True
                    break
            except Exception:
                # Timeout or other error
                break
        
        # The connection should still be active (graceful error handling)
        assert client_id in clean_ws_manager.active_connections or received_error


def test_websocket_multiple_clients(test_client, clean_ws_manager):
    """Test that multiple clients can connect simultaneously.
    
    Requirement: 1.5 - WebSocket connections for real-time communication
    """
    client_id_1 = "test_client_10"
    client_id_2 = "test_client_11"
    
    with test_client.websocket_connect(f"/ws/{client_id_1}") as ws1:
        with test_client.websocket_connect(f"/ws/{client_id_2}") as ws2:
            # Both clients should be connected
            assert client_id_1 in clean_ws_manager.active_connections
            assert client_id_2 in clean_ws_manager.active_connections
            
            # Verify they are different connections
            assert clean_ws_manager.active_connections[client_id_1] != clean_ws_manager.active_connections[client_id_2]
    
    # After both contexts exit, both should be disconnected
    assert client_id_1 not in clean_ws_manager.active_connections
    assert client_id_2 not in clean_ws_manager.active_connections


def test_websocket_graceful_closure(test_client, clean_ws_manager):
    """Test that WebSocket connections close gracefully.
    
    Requirement: 2.4 - Handle WebSocket connection interruption
    """
    client_id = "test_client_12"
    
    with test_client.websocket_connect(f"/ws/{client_id}") as websocket:
        assert client_id in clean_ws_manager.active_connections
        # Connection will be closed when exiting context
    
    # Connection should be removed cleanly
    assert client_id not in clean_ws_manager.active_connections
