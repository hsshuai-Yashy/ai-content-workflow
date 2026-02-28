"""Property-based tests for article content operations.

This module tests the correctness properties related to article content
persistence and updates.

Feature: web-ui-enhancements
"""

import pytest
from hypothesis import given, strategies as st, settings
from datetime import datetime
import tempfile

from src.models import Article, ArticleStatus, Content
from src.storage import JSONStorage


# Strategy for generating content sections
@st.composite
def content_sections_strategy(draw):
    """Generate a dictionary of content sections.
    
    Returns:
        Dict[str, str] mapping section titles to content
    """
    num_sections = draw(st.integers(min_value=1, max_value=5))
    sections = {}
    
    for i in range(num_sections):
        # Use simple alphanumeric strings to avoid encoding issues
        title = f"Section_{i}_{draw(st.integers(min_value=1, max_value=1000))}"
        content = draw(st.text(min_size=10, max_size=200, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters=' .,!?'
        )))
        sections[title] = content
    
    return sections


# Feature: web-ui-enhancements, Property 4: Content persistence after edit
@settings(max_examples=50)
@given(
    initial_sections=content_sections_strategy(),
    updated_sections=content_sections_strategy()
)
def test_content_persistence_after_edit_property(initial_sections, updated_sections):
    """Property 4: Content persistence after edit
    
    **Validates: Requirements 4.2**
    
    For any valid content update to an article, retrieving the article
    immediately after the update should return the updated content.
    
    This property ensures that:
    1. Content updates are persisted to storage
    2. Retrieved content matches the updated content exactly
    3. No data is lost or corrupted during the update
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create an article with initial content
        article = Article(
            id="art_test",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=Content(sections=initial_sections),
            content_versions=[Content(sections=initial_sections)],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        # Save the article
        storage.save_article(article)
        
        # Update the article content
        article.content = Content(sections=updated_sections)
        storage.save_article(article)
        
        # Retrieve the article
        retrieved_article = storage.load_article("art_test")
        
        # Property: Retrieved content must match updated content exactly
        assert retrieved_article is not None, "Article should be retrievable after update"
        assert retrieved_article.content is not None, "Article should have content after update"
        
        retrieved_sections = retrieved_article.content.sections
        
        # Verify all updated sections are present
        assert set(retrieved_sections.keys()) == set(updated_sections.keys()), \
            f"Section titles don't match. Expected {set(updated_sections.keys())}, " \
            f"got {set(retrieved_sections.keys())}"
        
        # Verify content of each section matches exactly
        for title, content in updated_sections.items():
            assert title in retrieved_sections, f"Section '{title}' missing from retrieved content"
            assert retrieved_sections[title] == content, \
                f"Content mismatch for section '{title}'. " \
                f"Expected: {content[:50]}..., Got: {retrieved_sections[title][:50]}..."


# Feature: web-ui-enhancements, Property 4: Content persistence with empty sections
@settings(max_examples=30)
@given(
    sections=content_sections_strategy()
)
def test_content_persistence_empty_section(sections):
    """Property 4: Content persistence with empty section values
    
    **Validates: Requirements 4.2**
    
    Test that content updates work correctly even when some sections have empty content.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Add an empty section
        sections_with_empty = dict(sections)
        sections_with_empty["Empty_Section"] = ""
        
        # Create and save article
        article = Article(
            id="art_empty",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=Content(sections=sections_with_empty),
            content_versions=[Content(sections=sections_with_empty)],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article)
        
        # Retrieve and verify
        retrieved = storage.load_article("art_empty")
        
        assert retrieved is not None
        assert retrieved.content is not None
        assert "Empty_Section" in retrieved.content.sections
        assert retrieved.content.sections["Empty_Section"] == ""


# Feature: web-ui-enhancements, Property 4: Multiple updates preserve latest content
@settings(max_examples=30)
@given(
    updates=st.lists(content_sections_strategy(), min_size=2, max_size=5)
)
def test_multiple_updates_preserve_latest(updates):
    """Property 4: Multiple sequential updates preserve the latest content
    
    **Validates: Requirements 4.2**
    
    Test that when an article is updated multiple times, the final retrieved
    content matches the last update.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create initial article
        article = Article(
            id="art_multi",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=Content(sections=updates[0]),
            content_versions=[Content(sections=updates[0])],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article)
        
        # Apply multiple updates
        for update_sections in updates[1:]:
            article.content = Content(sections=update_sections)
            storage.save_article(article)
        
        # Retrieve and verify final state
        retrieved = storage.load_article("art_multi")
        
        assert retrieved is not None
        assert retrieved.content is not None
        
        # Should match the last update
        final_sections = updates[-1]
        retrieved_sections = retrieved.content.sections
        
        assert set(retrieved_sections.keys()) == set(final_sections.keys()), \
            "Final content should match last update"
        
        for title, content in final_sections.items():
            assert retrieved_sections[title] == content, \
                f"Section '{title}' should match last update"


# Feature: web-ui-enhancements, Property 4: Content update doesn't affect other articles
@settings(max_examples=30)
@given(
    article1_sections=content_sections_strategy(),
    article2_sections=content_sections_strategy(),
    article1_update=content_sections_strategy()
)
def test_content_update_isolation(article1_sections, article2_sections, article1_update):
    """Property 4: Content updates are isolated to specific articles
    
    **Validates: Requirements 4.2**
    
    Test that updating one article's content doesn't affect other articles.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create two articles
        article1 = Article(
            id="art_1",
            title="Article 1",
            inspiration_id="insp_1",
            outline=None,
            content=Content(sections=article1_sections),
            content_versions=[Content(sections=article1_sections)],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        article2 = Article(
            id="art_2",
            title="Article 2",
            inspiration_id="insp_2",
            outline=None,
            content=Content(sections=article2_sections),
            content_versions=[Content(sections=article2_sections)],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article1)
        storage.save_article(article2)
        
        # Update article1
        article1.content = Content(sections=article1_update)
        storage.save_article(article1)
        
        # Retrieve both articles
        retrieved1 = storage.load_article("art_1")
        retrieved2 = storage.load_article("art_2")
        
        # Article 1 should have updated content
        assert retrieved1.content.sections == article1_update
        
        # Article 2 should have original content (unchanged)
        assert retrieved2.content.sections == article2_sections, \
            "Article 2 content should not be affected by Article 1 update"



# Feature: web-ui-enhancements, Property 1: Section content delivery completeness
@settings(max_examples=50)
@given(
    num_sections=st.integers(min_value=1, max_value=10)
)
def test_section_content_delivery_completeness_property(num_sections):
    """Property 1: Section content delivery completeness
    
    **Validates: Requirements 2.2**
    
    For any article with N sections being generated, exactly N content messages
    should be sent through the WebSocket connection, one for each section.
    
    This property ensures that:
    1. All sections generate content messages
    2. No duplicate messages are sent
    3. The number of messages matches the number of sections
    """
    from unittest.mock import AsyncMock, Mock
    from src.web.websocket import WebSocketManager, MessageType
    from src.models import Outline, OutlineSection
    
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    original_send = ws_manager.send_message
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Create an outline with N sections
    sections = [
        OutlineSection(
            title=f"Section_{i}",
            subsections=[]
        )
        for i in range(num_sections)
    ]
    
    outline = Outline(sections=sections)
    
    # Simulate content generation with WebSocket updates
    import asyncio
    
    async def simulate_generation():
        """Simulate generating content for all sections."""
        for section in outline.sections:
            # Send content message for each section
            await ws_manager.send_content(
                client_id="test_client",
                section_title=section.title,
                content=f"Content for {section.title}"
            )
    
    # Run the simulation
    asyncio.run(simulate_generation())
    
    # Property: Exactly N content messages should be sent
    content_messages = [
        msg for msg in sent_messages
        if msg.type == MessageType.CONTENT
    ]
    
    assert len(content_messages) == num_sections, \
        f"Expected {num_sections} content messages, but got {len(content_messages)}"
    
    # Property: Each section should have exactly one message
    section_titles = [section.title for section in outline.sections]
    message_titles = [msg.data["section_title"] for msg in content_messages]
    
    assert set(message_titles) == set(section_titles), \
        f"Message titles {set(message_titles)} don't match section titles {set(section_titles)}"
    
    # Property: No duplicate messages for the same section
    assert len(message_titles) == len(set(message_titles)), \
        f"Duplicate messages detected: {message_titles}"


# Feature: web-ui-enhancements, Property 1: Section content delivery with partial generation
@settings(max_examples=30)
@given(
    total_sections=st.integers(min_value=3, max_value=10),
    sections_to_generate=st.integers(min_value=1, max_value=5)
)
def test_section_content_delivery_partial_generation(total_sections, sections_to_generate):
    """Property 1: Section content delivery for partial generation
    
    **Validates: Requirements 2.2**
    
    When generating only a subset of sections, exactly M content messages
    should be sent for M selected sections (where M <= N total sections).
    """
    from unittest.mock import AsyncMock, Mock
    from src.web.websocket import WebSocketManager, MessageType
    from src.models import Outline, OutlineSection
    
    # Ensure sections_to_generate doesn't exceed total_sections
    sections_to_generate = min(sections_to_generate, total_sections)
    
    # Create a WebSocket manager
    ws_manager = WebSocketManager()
    
    # Track sent messages
    sent_messages = []
    
    async def mock_send_message(client_id, message):
        """Mock send_message to track sent messages."""
        sent_messages.append(message)
    
    ws_manager.send_message = mock_send_message
    
    # Create an outline with N sections
    all_sections = [
        OutlineSection(
            title=f"Section_{i}",
            subsections=[]
        )
        for i in range(total_sections)
    ]
    
    # Select M sections to generate
    selected_sections = all_sections[:sections_to_generate]
    
    # Simulate partial content generation
    import asyncio
    
    async def simulate_partial_generation():
        """Simulate generating content for selected sections only."""
        for section in selected_sections:
            await ws_manager.send_content(
                client_id="test_client",
                section_title=section.title,
                content=f"Content for {section.title}"
            )
    
    # Run the simulation
    asyncio.run(simulate_partial_generation())
    
    # Property: Exactly M content messages should be sent
    content_messages = [
        msg for msg in sent_messages
        if msg.type == MessageType.CONTENT
    ]
    
    assert len(content_messages) == sections_to_generate, \
        f"Expected {sections_to_generate} content messages, but got {len(content_messages)}"
    
    # Property: Only selected sections should have messages
    selected_titles = [section.title for section in selected_sections]
    message_titles = [msg.data["section_title"] for msg in content_messages]
    
    assert set(message_titles) == set(selected_titles), \
        f"Message titles {set(message_titles)} don't match selected titles {set(selected_titles)}"



# Feature: web-ui-enhancements, Property 5: Version preservation during optimization
@settings(max_examples=50)
@given(
    original_sections=content_sections_strategy(),
    optimization_type=st.sampled_from(["general", "grammar", "style", "readability"])
)
def test_version_preservation_during_optimization_property(original_sections, optimization_type):
    """Property 5: Version preservation during optimization
    
    **Validates: Requirements 4.4**
    
    For any article optimization operation, the content before optimization
    should appear in the article's version history after optimization completes.
    
    This property ensures that:
    1. Original content is preserved in version history
    2. Version history grows by exactly one entry
    3. The preserved version matches the original content exactly
    """
    from unittest.mock import Mock
    from src.ai_provider import AIProviderInterface
    
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create a mock AI provider that returns "optimized" content
        mock_ai_provider = Mock(spec=AIProviderInterface)
        mock_ai_provider.optimize_content = Mock(
            side_effect=lambda content, opt_type: f"[OPTIMIZED] {content}"
        )
        
        # Create an article with original content
        original_content = Content(sections=original_sections)
        article = Article(
            id="art_optimize",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=original_content,
            content_versions=[],  # Start with empty version history
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article)
        
        # Record the original version count
        original_version_count = len(article.content_versions)
        
        # Perform optimization (simulating WorkflowManager.optimize_content)
        # Save current version to history
        article.content_versions.append(article.content)
        
        # Optimize each section
        optimized_sections = {}
        for title, content in article.content.sections.items():
            optimized = mock_ai_provider.optimize_content(content, optimization_type)
            optimized_sections[title] = optimized
        
        # Create new optimized content
        article.content = Content(sections=optimized_sections)
        
        storage.save_article(article)
        
        # Retrieve the article
        retrieved = storage.load_article("art_optimize")
        
        # Property 1: Version history should grow by exactly one
        assert len(retrieved.content_versions) == original_version_count + 1, \
            f"Version history should grow by 1, but grew by {len(retrieved.content_versions) - original_version_count}"
        
        # Property 2: The last version in history should match the original content
        preserved_version = retrieved.content_versions[-1]
        assert preserved_version.sections == original_sections, \
            "Preserved version should match original content exactly"
        
        # Property 3: Current content should be different from original (optimized)
        assert retrieved.content.sections != original_sections, \
            "Current content should be optimized (different from original)"
        
        # Property 4: All original section titles should be preserved
        assert set(retrieved.content.sections.keys()) == set(original_sections.keys()), \
            "Section titles should remain the same after optimization"


# Feature: web-ui-enhancements, Property 5: Multiple optimizations preserve all versions
@settings(max_examples=30)
@given(
    original_sections=content_sections_strategy(),
    num_optimizations=st.integers(min_value=1, max_value=5)
)
def test_multiple_optimizations_preserve_all_versions(original_sections, num_optimizations):
    """Property 5: Multiple optimizations preserve all intermediate versions
    
    **Validates: Requirements 4.4**
    
    When an article is optimized multiple times, all intermediate versions
    should be preserved in the version history.
    """
    from unittest.mock import Mock
    from src.ai_provider import AIProviderInterface
    
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Create a mock AI provider
        mock_ai_provider = Mock(spec=AIProviderInterface)
        
        # Track optimization iterations
        optimization_counter = [0]
        
        def mock_optimize(content, opt_type):
            optimization_counter[0] += 1
            return f"[V{optimization_counter[0]}] {content}"
        
        mock_ai_provider.optimize_content = Mock(side_effect=mock_optimize)
        
        # Create an article
        article = Article(
            id="art_multi_opt",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=Content(sections=original_sections),
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article)
        
        # Perform multiple optimizations
        all_versions = [dict(original_sections)]  # Track all versions
        
        for i in range(num_optimizations):
            # Save current version to history
            article.content_versions.append(article.content)
            
            # Optimize
            optimized_sections = {}
            for title, content in article.content.sections.items():
                optimized = mock_ai_provider.optimize_content(content, "general")
                optimized_sections[title] = optimized
            
            article.content = Content(sections=optimized_sections)
            all_versions.append(dict(optimized_sections))
            
            storage.save_article(article)
        
        # Retrieve the article
        retrieved = storage.load_article("art_multi_opt")
        
        # Property: Version history should contain all intermediate versions
        assert len(retrieved.content_versions) == num_optimizations, \
            f"Expected {num_optimizations} versions in history, got {len(retrieved.content_versions)}"
        
        # Property: Each version in history should match the corresponding optimization
        for i, version in enumerate(retrieved.content_versions):
            expected_version = all_versions[i]
            assert version.sections == expected_version, \
                f"Version {i} doesn't match expected content"
        
        # Property: Current content should be the latest optimization
        assert retrieved.content.sections == all_versions[-1], \
            "Current content should match the latest optimization"


# Feature: web-ui-enhancements, Property 5: Version preservation with empty content
@settings(max_examples=30)
@given(
    sections=content_sections_strategy()
)
def test_version_preservation_with_empty_sections(sections):
    """Property 5: Version preservation works with empty section content
    
    **Validates: Requirements 4.4**
    
    Test that version preservation works correctly even when some sections
    have empty content.
    """
    from unittest.mock import Mock
    from src.ai_provider import AIProviderInterface
    
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = JSONStorage(tmpdir)
        
        # Add an empty section
        sections_with_empty = dict(sections)
        sections_with_empty["Empty_Section"] = ""
        
        # Create mock AI provider
        mock_ai_provider = Mock(spec=AIProviderInterface)
        mock_ai_provider.optimize_content = Mock(
            side_effect=lambda content, opt_type: f"[OPT] {content}" if content else "[OPT] (was empty)"
        )
        
        # Create article
        article = Article(
            id="art_empty_opt",
            title="Test Article",
            inspiration_id="insp_test",
            outline=None,
            content=Content(sections=sections_with_empty),
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now(),
            published_at=None
        )
        
        storage.save_article(article)
        
        # Optimize
        article.content_versions.append(article.content)
        
        optimized_sections = {}
        for title, content in article.content.sections.items():
            optimized = mock_ai_provider.optimize_content(content, "general")
            optimized_sections[title] = optimized
        
        article.content = Content(sections=optimized_sections)
        storage.save_article(article)
        
        # Retrieve and verify
        retrieved = storage.load_article("art_empty_opt")
        
        # Property: Empty section should be preserved in version history
        assert len(retrieved.content_versions) == 1
        preserved = retrieved.content_versions[0]
        assert "Empty_Section" in preserved.sections
        assert preserved.sections["Empty_Section"] == "", \
            "Empty section should be preserved exactly as it was"
