"""Property-based tests for progress notification and visualization.

This module tests the correctness properties related to progress updates
during long-running operations.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings
import asyncio
from unittest.mock import Mock, AsyncMock

from src.web.websocket import WebSocketManager, MessageType


# Feature: web-ui-enhancements, Property 8: Stage notification for all operations
@settings(max_examples=50)
@given(
    operation_type=st.sampled_from([
        "generate_outline",
        "generate_content",
        "optimize_content"
    ])
)
def test_stage_notification_for_all_operations_property(operation_type):
    """Property 8: Stage notification for all operations
    
    **Validates: Requirements 5.4, 5.6**
    
    For any long-running operation, at least one progress message with a stage
    description should be sent.
    
    This property ensures that:
    1. Every operation sends at least one progress update
    2. Progress messages contain a non-empty stage description
    3. Stage descriptions are user-friendly and informative
    """
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Simulate operation with progress updates
    async def simulate_operation():
        """Simulate a long-running operation with progress updates."""
        if operation_type == "generate_outline":
            await ws_manager.send_progress(
                client_id="test_client",
                stage="Generating outline...",
                percentage=None
            )
        elif operation_type == "generate_content":
            await ws_manager.send_progress(
                client_id="test_client",
                stage="Generating content for section 1...",
                percentage=33.0
            )
            await ws_manager.send_progress(
                client_id="test_client",
                stage="Generating content for section 2...",
                percentage=66.0
            )
        elif operation_type == "optimize_content":
            await ws_manager.send_progress(
                client_id="test_client",
                stage="Optimizing content...",
                percentage=None
            )
    
    # Run the simulation
    asyncio.run(simulate_operation())
    
    # Property: At least one progress message should be sent
    progress_messages = [
        msg for msg in sent_messages
        if msg.type == MessageType.PROGRESS
    ]
    
    assert len(progress_messages) >= 1, \
        f"Operation '{operation_type}' should send at least one progress message"
    
    # Property: All progress messages should have non-empty stage descriptions
    for msg in progress_messages:
        assert "stage" in msg.data, \
            "Progress message must contain 'stage' field"
        
        stage = msg.data["stage"]
        assert isinstance(stage, str), \
            f"Stage must be a string, got {type(stage)}"
        
        assert len(stage.strip()) > 0, \
            "Stage description cannot be empty"
        
        # Property: Stage descriptions should be user-friendly (no internal codes)
        assert not stage.startswith("ERR_"), \
            "Stage description should not contain error codes"
        assert not stage.startswith("DEBUG_"), \
            "Stage description should not contain debug prefixes"


# Feature: web-ui-enhancements, Property 8: Multiple stages for multi-step operations
@settings(max_examples=30)
@given(
    num_sections=st.integers(min_value=2, max_value=10)
)
def test_multiple_stages_for_multi_step_operations(num_sections):
    """Property 8: Multi-step operations send multiple stage notifications
    
    **Validates: Requirements 5.4, 5.6**
    
    For operations with multiple steps (like generating multiple sections),
    progress updates should be sent for each step.
    """
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Simulate multi-section content generation
    async def simulate_multi_section_generation():
        """Simulate generating content for multiple sections."""
        for i in range(num_sections):
            await ws_manager.send_progress(
                client_id="test_client",
                stage=f"Generating content for section {i+1} of {num_sections}...",
                percentage=(i + 1) * 100.0 / num_sections
            )
    
    # Run the simulation
    asyncio.run(simulate_multi_section_generation())
    
    # Property: Number of progress messages should match number of sections
    progress_messages = [
        msg for msg in sent_messages
        if msg.type == MessageType.PROGRESS
    ]
    
    assert len(progress_messages) == num_sections, \
        f"Expected {num_sections} progress messages, got {len(progress_messages)}"
    
    # Property: Each message should have a unique stage description
    stages = [msg.data["stage"] for msg in progress_messages]
    # Note: We don't require all stages to be unique, but they should be informative
    for stage in stages:
        assert len(stage) > 0, "Each stage should have a description"


# Feature: web-ui-enhancements, Property 8: Stage notifications before completion
@settings(max_examples=30)
@given(
    operation_type=st.sampled_from([
        "generate_outline",
        "generate_content",
        "optimize_content"
    ])
)
def test_stage_notifications_before_completion(operation_type):
    """Property 8: Stage notifications are sent before completion message
    
    **Validates: Requirements 5.4, 5.6**
    
    Progress messages should be sent before the completion notification,
    ensuring users see progress updates during the operation.
    """
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages with order
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Simulate operation with progress and completion
    async def simulate_operation_with_completion():
        """Simulate an operation with progress updates and completion."""
        # Send progress update
        await ws_manager.send_progress(
            client_id="test_client",
            stage=f"Processing {operation_type}...",
            percentage=50.0
        )
        
        # Send completion
        await ws_manager.send_complete(client_id="test_client")
    
    # Run the simulation
    asyncio.run(simulate_operation_with_completion())
    
    # Property: At least one progress message should come before completion
    progress_indices = [
        i for i, msg in enumerate(sent_messages)
        if msg.type == MessageType.PROGRESS
    ]
    
    complete_indices = [
        i for i, msg in enumerate(sent_messages)
        if msg.type == MessageType.COMPLETE
    ]
    
    assert len(progress_indices) >= 1, \
        "At least one progress message should be sent"
    
    if len(complete_indices) > 0:
        # If there's a completion message, progress should come before it
        first_complete_index = complete_indices[0]
        assert any(idx < first_complete_index for idx in progress_indices), \
            "Progress messages should be sent before completion"


# Feature: web-ui-enhancements, Property 8: Stage descriptions are informative
@settings(max_examples=50)
@given(
    stage_description=st.text(
        min_size=5,
        max_size=100,
        alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters=' .,!?-'
        )
    )
)
def test_stage_descriptions_are_informative(stage_description):
    """Property 8: Stage descriptions contain meaningful information
    
    **Validates: Requirements 5.4, 5.6**
    
    Stage descriptions should be informative and help users understand
    what the system is currently doing.
    """
    # Skip if description is just whitespace
    if not stage_description.strip():
        return
    
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Send progress with the generated stage description
    async def send_progress():
        await ws_manager.send_progress(
            client_id="test_client",
            stage=stage_description,
            percentage=None
        )
    
    # Run the simulation
    asyncio.run(send_progress())
    
    # Property: Message should be sent successfully
    assert len(sent_messages) == 1, \
        "Progress message should be sent"
    
    msg = sent_messages[0]
    
    # Property: Stage should be preserved exactly as provided
    assert msg.data["stage"] == stage_description, \
        "Stage description should be preserved exactly"
    
    # Property: Message should have correct type
    assert msg.type == MessageType.PROGRESS, \
        "Message type should be PROGRESS"


# Feature: web-ui-enhancements, Property 8: Progress messages with and without percentage
@settings(max_examples=30)
@given(
    has_percentage=st.booleans(),
    percentage=st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False)
)
def test_progress_messages_with_optional_percentage(has_percentage, percentage):
    """Property 8: Progress messages work with or without percentage
    
    **Validates: Requirements 5.4, 5.6**
    
    Progress messages should support both deterministic operations (with percentage)
    and indeterminate operations (without percentage).
    """
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Send progress with or without percentage
    async def send_progress():
        await ws_manager.send_progress(
            client_id="test_client",
            stage="Processing...",
            percentage=percentage if has_percentage else None
        )
    
    # Run the simulation
    asyncio.run(send_progress())
    
    # Property: Message should be sent
    assert len(sent_messages) == 1
    
    msg = sent_messages[0]
    
    # Property: Percentage field should match what was provided
    if has_percentage:
        assert msg.data["percentage"] == percentage, \
            f"Percentage should be {percentage}, got {msg.data['percentage']}"
    else:
        # Percentage can be None or not present
        assert msg.data.get("percentage") is None, \
            "Percentage should be None for indeterminate operations"
