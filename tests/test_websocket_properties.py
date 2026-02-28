"""
Property-based tests for WebSocket protocol and message handling.

This module uses hypothesis to test universal properties of the WebSocket
communication protocol across a wide range of inputs.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import AsyncMock, MagicMock, patch
from src.web.websocket import (
    MessageType,
    WebSocketMessage,
    ProgressData,
    ContentData,
    ErrorData,
    WebSocketManager
)


# Strategies for generating valid WebSocket data
stage_text = st.text(min_size=1, max_size=100)
percentage_values = st.one_of(st.none(), st.floats(min_value=0.0, max_value=100.0, allow_nan=False))
section_titles = st.text(min_size=1, max_size=200)
content_text = st.text(min_size=0, max_size=5000)
error_types = st.text(min_size=1, max_size=50)
error_messages = st.text(min_size=1, max_size=500)
suggestions = st.one_of(st.none(), st.text(min_size=1, max_size=200))
client_ids = st.text(min_size=1, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    whitelist_characters='-_'
))


class TestWebSocketMessageProtocolCompliance:
    """Property-based tests for WebSocket message protocol compliance."""
    
    @settings(max_examples=100)
    @given(stage=stage_text, percentage=percentage_values)
    def test_property_28_progress_message_compliance(self, stage, percentage):
        """
        Property 28: WebSocket message protocol compliance (Progress messages)
        
        For any WebSocket progress message sent by the system, it must have
        a valid message type (progress) and include all required fields for that type.
        
        Feature: web-ui-enhancements, Property 28: WebSocket message protocol compliance
        Validates: Requirements 12.2
        """
        # Create progress data
        progress_data = ProgressData(stage=stage, percentage=percentage)
        
        # Create WebSocket message
        message = WebSocketMessage(
            type=MessageType.PROGRESS,
            data=progress_data.model_dump()
        )
        
        # Verify message type is valid
        assert message.type == MessageType.PROGRESS, \
            f"Message type should be PROGRESS, got {message.type}"
        
        # Verify message has data field
        assert hasattr(message, 'data'), \
            "Message must have 'data' field"
        
        # Verify data is a dictionary
        assert isinstance(message.data, dict), \
            f"Message data should be a dict, got {type(message.data)}"
        
        # Verify required fields for progress message
        assert 'stage' in message.data, \
            "Progress message must contain 'stage' field"
        
        # Verify stage value matches
        assert message.data['stage'] == stage, \
            f"Stage should be '{stage}', got '{message.data['stage']}'"
        
        # Verify percentage field exists (can be None)
        assert 'percentage' in message.data, \
            "Progress message must contain 'percentage' field"
        
        # If percentage is provided, verify it's in valid range
        if message.data['percentage'] is not None:
            assert 0.0 <= message.data['percentage'] <= 100.0, \
                f"Percentage should be between 0 and 100, got {message.data['percentage']}"
        
        # Verify message can be serialized to dict
        message_dict = message.model_dump()
        assert 'type' in message_dict, \
            "Serialized message must contain 'type' field"
        assert 'data' in message_dict, \
            "Serialized message must contain 'data' field"
    
    @settings(max_examples=100)
    @given(section_title=section_titles, content=content_text)
    def test_property_28_content_message_compliance(self, section_title, content):
        """
        Property 28: WebSocket message protocol compliance (Content messages)
        
        For any WebSocket content message sent by the system, it must have
        a valid message type (content) and include all required fields for that type.
        
        Feature: web-ui-enhancements, Property 28: WebSocket message protocol compliance
        Validates: Requirements 12.3
        """
        # Create content data
        content_data = ContentData(section_title=section_title, content=content)
        
        # Create WebSocket message
        message = WebSocketMessage(
            type=MessageType.CONTENT,
            data=content_data.model_dump()
        )
        
        # Verify message type is valid
        assert message.type == MessageType.CONTENT, \
            f"Message type should be CONTENT, got {message.type}"
        
        # Verify message has data field
        assert hasattr(message, 'data'), \
            "Message must have 'data' field"
        
        # Verify data is a dictionary
        assert isinstance(message.data, dict), \
            f"Message data should be a dict, got {type(message.data)}"
        
        # Verify required fields for content message
        assert 'section_title' in message.data, \
            "Content message must contain 'section_title' field"
        
        assert 'content' in message.data, \
            "Content message must contain 'content' field"
        
        # Verify values match
        assert message.data['section_title'] == section_title, \
            f"Section title should be '{section_title}', got '{message.data['section_title']}'"
        
        assert message.data['content'] == content, \
            f"Content should match input"
        
        # Verify message can be serialized to dict
        message_dict = message.model_dump()
        assert 'type' in message_dict, \
            "Serialized message must contain 'type' field"
        assert 'data' in message_dict, \
            "Serialized message must contain 'data' field"
    
    @settings(max_examples=100)
    @given(error_type=error_types, error_message=error_messages, suggestion=suggestions)
    def test_property_28_error_message_compliance(self, error_type, error_message, suggestion):
        """
        Property 28: WebSocket message protocol compliance (Error messages)
        
        For any WebSocket error message sent by the system, it must have
        a valid message type (error) and include all required fields for that type.
        
        Feature: web-ui-enhancements, Property 28: WebSocket message protocol compliance
        Validates: Requirements 12.4
        """
        # Create error data
        error_data = ErrorData(
            error_type=error_type,
            message=error_message,
            suggestion=suggestion
        )
        
        # Create WebSocket message
        message = WebSocketMessage(
            type=MessageType.ERROR,
            data=error_data.model_dump()
        )
        
        # Verify message type is valid
        assert message.type == MessageType.ERROR, \
            f"Message type should be ERROR, got {message.type}"
        
        # Verify message has data field
        assert hasattr(message, 'data'), \
            "Message must have 'data' field"
        
        # Verify data is a dictionary
        assert isinstance(message.data, dict), \
            f"Message data should be a dict, got {type(message.data)}"
        
        # Verify required fields for error message
        assert 'error_type' in message.data, \
            "Error message must contain 'error_type' field"
        
        assert 'message' in message.data, \
            "Error message must contain 'message' field"
        
        # Verify values match
        assert message.data['error_type'] == error_type, \
            f"Error type should be '{error_type}', got '{message.data['error_type']}'"
        
        assert message.data['message'] == error_message, \
            f"Error message should match input"
        
        # Verify suggestion field exists (can be None)
        assert 'suggestion' in message.data, \
            "Error message must contain 'suggestion' field"
        
        # Verify message can be serialized to dict
        message_dict = message.model_dump()
        assert 'type' in message_dict, \
            "Serialized message must contain 'type' field"
        assert 'data' in message_dict, \
            "Serialized message must contain 'data' field"
    
    @settings(max_examples=100)
    @given(message_type=st.sampled_from([MessageType.COMPLETE, MessageType.PING, MessageType.PONG]))
    def test_property_28_simple_message_compliance(self, message_type):
        """
        Property 28: WebSocket message protocol compliance (Simple messages)
        
        For any WebSocket simple message (complete, ping, pong) sent by the system,
        it must have a valid message type and data field.
        
        Feature: web-ui-enhancements, Property 28: WebSocket message protocol compliance
        Validates: Requirements 12.5
        """
        # Create WebSocket message with empty data
        message = WebSocketMessage(
            type=message_type,
            data={}
        )
        
        # Verify message type is valid
        assert message.type == message_type, \
            f"Message type should be {message_type}, got {message.type}"
        
        # Verify message has data field
        assert hasattr(message, 'data'), \
            "Message must have 'data' field"
        
        # Verify data is a dictionary
        assert isinstance(message.data, dict), \
            f"Message data should be a dict, got {type(message.data)}"
        
        # Verify message can be serialized to dict
        message_dict = message.model_dump()
        assert 'type' in message_dict, \
            "Serialized message must contain 'type' field"
        assert 'data' in message_dict, \
            "Serialized message must contain 'data' field"


class TestWebSocketMessageValidation:
    """Property-based tests for WebSocket message validation."""
    
    @settings(max_examples=100)
    @given(
        stage=stage_text,
        percentage=st.floats(min_value=-1000.0, max_value=1000.0, allow_nan=False)
    )
    def test_property_29_progress_percentage_validation(self, stage, percentage):
        """
        Property 29: WebSocket message validation (Progress percentage)
        
        For any incoming WebSocket progress message, if the percentage is outside
        the valid range (0-100), it should be handled appropriately.
        
        Feature: web-ui-enhancements, Property 29: WebSocket message validation
        Validates: Requirements 12.6
        """
        # Valid percentages should work
        if percentage is None or (0.0 <= percentage <= 100.0):
            progress_data = ProgressData(stage=stage, percentage=percentage)
            assert progress_data.stage == stage
            assert progress_data.percentage == percentage
        else:
            # Invalid percentages should still be accepted by the model
            # (validation happens at a higher level)
            progress_data = ProgressData(stage=stage, percentage=percentage)
            # The model accepts any float, validation is application-level
            assert progress_data.percentage == percentage
    
    @settings(max_examples=100)
    @given(
        valid_type=st.sampled_from([
            MessageType.PROGRESS,
            MessageType.CONTENT,
            MessageType.ERROR,
            MessageType.COMPLETE,
            MessageType.PING,
            MessageType.PONG
        ]),
        data=st.dictionaries(
            keys=st.text(min_size=1, max_size=50),
            values=st.one_of(st.text(), st.integers(), st.floats(allow_nan=False), st.booleans()),
            min_size=0,
            max_size=10
        )
    )
    def test_property_29_message_type_validation(self, valid_type, data):
        """
        Property 29: WebSocket message validation (Message type)
        
        For any WebSocket message with a valid message type, it should be
        accepted and properly structured.
        
        Feature: web-ui-enhancements, Property 29: WebSocket message validation
        Validates: Requirements 12.6
        """
        # Create message with valid type
        message = WebSocketMessage(type=valid_type, data=data)
        
        # Verify message is created successfully
        assert message.type == valid_type
        assert message.data == data
        
        # Verify message can be serialized
        message_dict = message.model_dump()
        assert message_dict['type'] == valid_type.value
        assert message_dict['data'] == data
    
    @settings(max_examples=100)
    @given(
        section_title=st.text(min_size=0, max_size=200),
        content=st.text(min_size=0, max_size=5000)
    )
    def test_property_29_content_data_validation(self, section_title, content):
        """
        Property 29: WebSocket message validation (Content data)
        
        For any content data, it should be validated and structured correctly.
        
        Feature: web-ui-enhancements, Property 29: WebSocket message validation
        Validates: Requirements 12.6
        """
        # Empty section titles should be accepted (validation at app level)
        content_data = ContentData(section_title=section_title, content=content)
        
        assert content_data.section_title == section_title
        assert content_data.content == content
        
        # Verify can be converted to dict
        data_dict = content_data.model_dump()
        assert 'section_title' in data_dict
        assert 'content' in data_dict


class TestWebSocketGracefulClosure:
    """Property-based tests for graceful WebSocket closure."""
    
    @settings(max_examples=100)
    @given(client_id=client_ids)
    @pytest.mark.asyncio
    async def test_property_30_graceful_disconnect(self, client_id):
        """
        Property 30: Graceful WebSocket closure
        
        For any WebSocket disconnection, the connection should be removed
        from the manager cleanly without errors.
        
        Feature: web-ui-enhancements, Property 30: Graceful WebSocket closure
        Validates: Requirements 12.7
        """
        # Create WebSocket manager
        manager = WebSocketManager()
        
        # Create mock WebSocket
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Verify connection is registered
        assert client_id in manager.active_connections
        assert manager.active_connections[client_id] == mock_websocket
        
        # Disconnect the client
        manager.disconnect(client_id)
        
        # Verify connection is removed
        assert client_id not in manager.active_connections
        
        # Verify disconnecting again doesn't cause errors
        manager.disconnect(client_id)  # Should not raise exception
        assert client_id not in manager.active_connections
    
    @settings(max_examples=100)
    @given(client_id=client_ids, stage=stage_text)
    @pytest.mark.asyncio
    async def test_property_30_send_after_disconnect(self, client_id, stage):
        """
        Property 30: Graceful WebSocket closure (Send after disconnect)
        
        For any attempt to send a message to a disconnected client,
        the operation should fail gracefully without raising exceptions.
        
        Feature: web-ui-enhancements, Property 30: Graceful WebSocket closure
        Validates: Requirements 12.7
        """
        # Create WebSocket manager
        manager = WebSocketManager()
        
        # Try to send to non-existent client (should not raise exception)
        await manager.send_progress(client_id, stage)
        
        # Verify no exception was raised and client is still not connected
        assert client_id not in manager.active_connections
    
    @settings(max_examples=100)
    @given(client_id=client_ids, stage=stage_text)
    @pytest.mark.asyncio
    async def test_property_30_send_failure_cleanup(self, client_id, stage):
        """
        Property 30: Graceful WebSocket closure (Send failure cleanup)
        
        For any WebSocket send failure, the connection should be cleaned up
        and removed from the manager.
        
        Feature: web-ui-enhancements, Property 30: Graceful WebSocket closure
        Validates: Requirements 12.7
        """
        # Create WebSocket manager
        manager = WebSocketManager()
        
        # Create mock WebSocket that fails on send
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock(side_effect=Exception("Connection closed"))
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Verify connection is registered
        assert client_id in manager.active_connections
        
        # Try to send a message (should fail and clean up)
        await manager.send_progress(client_id, stage)
        
        # Verify connection was removed after failure
        assert client_id not in manager.active_connections


class TestWebSocketManagerMethods:
    """Property-based tests for WebSocketManager convenience methods."""
    
    @settings(max_examples=100)
    @given(
        client_id=client_ids,
        stage=stage_text,
        percentage=percentage_values
    )
    @pytest.mark.asyncio
    async def test_send_progress_creates_valid_message(self, client_id, stage, percentage):
        """
        Test that send_progress creates a valid progress message.
        
        Feature: web-ui-enhancements
        Validates: Requirements 12.2
        """
        manager = WebSocketManager()
        
        # Create mock WebSocket
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Send progress
        await manager.send_progress(client_id, stage, percentage)
        
        # Verify send_json was called
        assert mock_websocket.send_json.called
        
        # Get the message that was sent
        sent_message = mock_websocket.send_json.call_args[0][0]
        
        # Verify message structure
        assert 'type' in sent_message
        assert sent_message['type'] == MessageType.PROGRESS.value
        assert 'data' in sent_message
        assert 'stage' in sent_message['data']
        assert sent_message['data']['stage'] == stage
        assert 'percentage' in sent_message['data']
        assert sent_message['data']['percentage'] == percentage
    
    @settings(max_examples=100)
    @given(
        client_id=client_ids,
        section_title=section_titles,
        content=content_text
    )
    @pytest.mark.asyncio
    async def test_send_content_creates_valid_message(self, client_id, section_title, content):
        """
        Test that send_content creates a valid content message.
        
        Feature: web-ui-enhancements
        Validates: Requirements 12.3
        """
        manager = WebSocketManager()
        
        # Create mock WebSocket
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Send content
        await manager.send_content(client_id, section_title, content)
        
        # Verify send_json was called
        assert mock_websocket.send_json.called
        
        # Get the message that was sent
        sent_message = mock_websocket.send_json.call_args[0][0]
        
        # Verify message structure
        assert 'type' in sent_message
        assert sent_message['type'] == MessageType.CONTENT.value
        assert 'data' in sent_message
        assert 'section_title' in sent_message['data']
        assert sent_message['data']['section_title'] == section_title
        assert 'content' in sent_message['data']
        assert sent_message['data']['content'] == content
    
    @settings(max_examples=100)
    @given(
        client_id=client_ids,
        error_type=error_types,
        error_message=error_messages,
        suggestion=suggestions
    )
    @pytest.mark.asyncio
    async def test_send_error_creates_valid_message(self, client_id, error_type, error_message, suggestion):
        """
        Test that send_error creates a valid error message.
        
        Feature: web-ui-enhancements
        Validates: Requirements 12.4
        """
        manager = WebSocketManager()
        
        # Create mock WebSocket
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Send error
        await manager.send_error(client_id, error_type, error_message, suggestion)
        
        # Verify send_json was called
        assert mock_websocket.send_json.called
        
        # Get the message that was sent
        sent_message = mock_websocket.send_json.call_args[0][0]
        
        # Verify message structure
        assert 'type' in sent_message
        assert sent_message['type'] == MessageType.ERROR.value
        assert 'data' in sent_message
        assert 'error_type' in sent_message['data']
        assert sent_message['data']['error_type'] == error_type
        assert 'message' in sent_message['data']
        assert sent_message['data']['message'] == error_message
        assert 'suggestion' in sent_message['data']
        assert sent_message['data']['suggestion'] == suggestion
    
    @settings(max_examples=100)
    @given(client_id=client_ids)
    @pytest.mark.asyncio
    async def test_send_complete_creates_valid_message(self, client_id):
        """
        Test that send_complete creates a valid complete message.
        
        Feature: web-ui-enhancements
        Validates: Requirements 12.5
        """
        manager = WebSocketManager()
        
        # Create mock WebSocket
        mock_websocket = AsyncMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        
        # Connect the client
        await manager.connect(client_id, mock_websocket)
        
        # Send complete
        await manager.send_complete(client_id)
        
        # Verify send_json was called
        assert mock_websocket.send_json.called
        
        # Get the message that was sent
        sent_message = mock_websocket.send_json.call_args[0][0]
        
        # Verify message structure
        assert 'type' in sent_message
        assert sent_message['type'] == MessageType.COMPLETE.value
        assert 'data' in sent_message
        assert isinstance(sent_message['data'], dict)
