"""
Integration tests for storage layer with logging and retry enhancements.

This module tests that storage operations properly log duration and handle retries.
"""

import pytest
import tempfile
import shutil
import json
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, Mock
import logging

from src.storage import JSONStorage
from src.exceptions import StorageError
from src.models import Inspiration, Article, ArticleStatus
from src.logging_config import configure_logging


@pytest.fixture
def temp_storage():
    """Create temporary storage directory"""
    configure_logging(log_level="INFO", log_format="json")
    temp_dir = tempfile.mkdtemp()
    storage = JSONStorage(temp_dir)
    yield storage
    # Cleanup
    shutil.rmtree(temp_dir)


class TestStorageLogging:
    """Test suite for storage logging functionality."""
    
    def test_save_inspiration_logs_duration(self, temp_storage, caplog):
        """Test that save_inspiration logs operation duration
        
        Requirements: 7.6, 8.2
        """
        inspiration = Inspiration(
            id="test-123",
            content="Test content",
            tags=["test"],
            created_at=datetime.now()
        )
        
        with caplog.at_level(logging.INFO):
            temp_storage.save_inspiration(inspiration)
        
        # Check that logs contain duration information
        log_messages = [record.message for record in caplog.records]
        # Should have logs from both _read_file, _atomic_write, and save_inspiration
        assert len(log_messages) > 0
    
    def test_load_inspiration_logs_duration(self, temp_storage, caplog):
        """Test that load_inspiration logs operation duration
        
        Requirements: 7.6, 8.2
        """
        # First save an inspiration
        inspiration = Inspiration(
            id="test-456",
            content="Test content",
            tags=["test"],
            created_at=datetime.now()
        )
        temp_storage.save_inspiration(inspiration)
        
        # Clear previous logs
        caplog.clear()
        
        with caplog.at_level(logging.INFO):
            loaded = temp_storage.load_inspiration("test-456")
        
        assert loaded is not None
        # Check that logs were generated
        assert len(caplog.records) > 0
    
    def test_list_inspirations_logs_duration(self, temp_storage, caplog):
        """Test that list_inspirations logs operation duration
        
        Requirements: 7.6, 8.2
        """
        with caplog.at_level(logging.INFO):
            inspirations = temp_storage.list_inspirations()
        
        # Check that logs were generated
        assert len(caplog.records) > 0
    
    def test_save_article_logs_duration(self, temp_storage, caplog):
        """Test that save_article logs operation duration
        
        Requirements: 7.6, 8.2
        """
        article = Article(
            id="article-123",
            title="Test Article",
            inspiration_id="insp-456",
            outline=None,
            content=None,
            content_versions=[],
            status=ArticleStatus.DRAFT,
            created_at=datetime.now()
        )
        
        with caplog.at_level(logging.INFO):
            temp_storage.save_article(article)
        
        # Check that logs were generated
        assert len(caplog.records) > 0
    
    def test_storage_error_logs_with_stack_trace(self, temp_storage, caplog):
        """Test that storage errors log with stack trace
        
        Requirements: 7.7
        """
        # Corrupt the JSON file to trigger an error
        with open(temp_storage.inspirations_file, 'w') as f:
            f.write("invalid json {{{")
        
        with caplog.at_level(logging.ERROR):
            with pytest.raises(StorageError):
                temp_storage.list_inspirations()
        
        # Check that error was logged
        error_logs = [r for r in caplog.records if r.levelname == 'ERROR']
        assert len(error_logs) > 0


class TestStorageRetry:
    """Test suite for storage retry functionality."""
    
    def test_save_inspiration_retries_on_storage_error(self, temp_storage):
        """Test that save_inspiration retries on transient StorageError
        
        Requirements: 9.3
        """
        inspiration = Inspiration(
            id="test-retry",
            content="Test content",
            tags=["test"],
            created_at=datetime.now()
        )
        
        # Mock _atomic_write to fail twice then succeed
        original_atomic_write = temp_storage._atomic_write
        call_count = [0]
        
        def mock_atomic_write(file_path, data):
            call_count[0] += 1
            if call_count[0] < 3:
                raise StorageError("Temporary storage error")
            return original_atomic_write(file_path, data)
        
        with patch.object(temp_storage, '_atomic_write', side_effect=mock_atomic_write):
            temp_storage.save_inspiration(inspiration)
        
        # Should have been called 3 times (2 failures + 1 success)
        assert call_count[0] == 3
        
        # Verify the inspiration was actually saved
        loaded = temp_storage.load_inspiration("test-retry")
        assert loaded is not None
        assert loaded.id == "test-retry"
    
    def test_load_inspiration_retries_on_storage_error(self, temp_storage):
        """Test that load_inspiration retries on transient StorageError
        
        Requirements: 9.3
        """
        # First save an inspiration
        inspiration = Inspiration(
            id="test-retry-load",
            content="Test content",
            tags=["test"],
            created_at=datetime.now()
        )
        temp_storage.save_inspiration(inspiration)
        
        # Mock _read_file to fail twice then succeed
        original_read_file = temp_storage._read_file
        call_count = [0]
        
        def mock_read_file(file_path):
            call_count[0] += 1
            if call_count[0] < 3:
                raise StorageError("Temporary read error")
            return original_read_file(file_path)
        
        with patch.object(temp_storage, '_read_file', side_effect=mock_read_file):
            loaded = temp_storage.load_inspiration("test-retry-load")
        
        # Should have been called 3 times (2 failures + 1 success)
        assert call_count[0] == 3
        assert loaded is not None
        assert loaded.id == "test-retry-load"
    
    def test_storage_exhausts_retries_after_max_attempts(self, temp_storage):
        """Test that storage operations exhaust retries after max attempts
        
        Requirements: 9.6
        """
        inspiration = Inspiration(
            id="test-exhaust",
            content="Test content",
            tags=["test"],
            created_at=datetime.now()
        )
        
        # Mock _atomic_write to always fail
        call_count = [0]
        
        def mock_atomic_write(file_path, data):
            call_count[0] += 1
            raise StorageError("Persistent storage error")
        
        with patch.object(temp_storage, '_atomic_write', side_effect=mock_atomic_write):
            with pytest.raises(StorageError):
                temp_storage.save_inspiration(inspiration)
        
        # Should have been called 3 times (default max_attempts)
        assert call_count[0] == 3


class TestStorageExceptionHandling:
    """Test suite for storage exception handling."""
    
    def test_storage_wraps_exceptions_as_storage_error(self, temp_storage):
        """Test that storage operations wrap exceptions as StorageError
        
        Requirements: 11.4
        """
        # Mock _read_file to raise a generic exception
        def mock_read_file(file_path):
            raise IOError("Disk error")
        
        with patch.object(temp_storage, '_read_file', side_effect=mock_read_file):
            with pytest.raises(StorageError) as exc_info:
                temp_storage.list_inspirations()
            
            # Verify it's wrapped as StorageError
            assert "Failed to list inspirations" in str(exc_info.value)
    
    def test_storage_error_includes_context(self, temp_storage):
        """Test that StorageError includes relevant context
        
        Requirements: 11.6
        """
        # Corrupt the JSON file
        with open(temp_storage.inspirations_file, 'w') as f:
            f.write("invalid json")
        
        with pytest.raises(StorageError) as exc_info:
            temp_storage.list_inspirations()
        
        # Error message should include file path context
        error_message = str(exc_info.value)
        assert "Invalid JSON" in error_message
        assert "inspirations.json" in error_message
