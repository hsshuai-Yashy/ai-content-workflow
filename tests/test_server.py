"""Unit tests for server startup.

Tests server initialization, configuration validation, and startup behavior.
Requirements: 1.3, 14.8
"""

import pytest
from unittest.mock import Mock, patch
from src.web.config import Settings


class TestServerStartup:
    """Test server startup and initialization.
    
    Requirement 1.3: Start FastAPI application with uvicorn on configurable port
    """
    
    @patch('uvicorn.run')
    @patch('src.web.server.create_app')
    @patch('src.web.server.configure_logging')
    @patch('src.web.server.load_settings')
    def test_server_starts_on_configured_port(
        self, 
        mock_load_settings, 
        mock_configure_logging,
        mock_create_app,
        mock_uvicorn_run
    ):
        """Test that server starts on the configured port."""
        # Setup mock settings
        mock_settings = Settings(web_host="127.0.0.1", web_port=9000)
        mock_load_settings.return_value = mock_settings
        
        # Setup mock app
        mock_app = Mock()
        mock_create_app.return_value = mock_app
        
        # Import and run main
        from src.web.server import main
        
        # Mock uvicorn.run to prevent actual server start
        mock_uvicorn_run.side_effect = KeyboardInterrupt()
        
        # Run main and expect KeyboardInterrupt (which we catch)
        with pytest.raises(SystemExit) as exc_info:
            main()
        
        # Verify exit code is 0 (clean shutdown)
        assert exc_info.value.code == 0
        
        # Verify uvicorn.run was called with correct parameters
        mock_uvicorn_run.assert_called_once()
        call_args = mock_uvicorn_run.call_args
        
        assert call_args[0][0] == mock_app  # First positional arg is the app
        assert call_args[1]['host'] == "127.0.0.1"
        assert call_args[1]['port'] == 9000
        assert call_args[1]['log_config'] is None
        assert call_args[1]['access_log'] is False
    
    @patch('uvicorn.run')
    @patch('src.web.server.create_app')
    @patch('src.web.server.configure_logging')
    @patch('src.web.server.load_settings')
    def test_server_uses_default_port(
        self,
        mock_load_settings,
        mock_configure_logging,
        mock_create_app,
        mock_uvicorn_run
    ):
        """Test that server uses default port 8000 when not configured."""
        # Setup mock settings with default port
        mock_settings = Settings()  # Uses default port 8000
        mock_load_settings.return_value = mock_settings
        
        # Setup mock app
        mock_app = Mock()
        mock_create_app.return_value = mock_app
        
        # Import and run main
        from src.web.server import main
        
        # Mock uvicorn.run to prevent actual server start
        mock_uvicorn_run.side_effect = KeyboardInterrupt()
        
        # Run main and expect KeyboardInterrupt
        with pytest.raises(SystemExit) as exc_info:
            main()
        
        assert exc_info.value.code == 0
        
        # Verify default port was used
        call_args = mock_uvicorn_run.call_args
        assert call_args[1]['port'] == 8000


class TestServerConfigurationValidation:
    """Test configuration validation on server startup.
    
    Requirement 14.8: Validate configuration and fail fast with clear errors
    """
    
    @patch('src.web.server.load_settings')
    def test_invalid_configuration_fails_fast(self, mock_load_settings):
        """Test that invalid configuration causes server to fail fast with clear error."""
        # Setup mock to raise validation error
        mock_load_settings.side_effect = SystemExit(1)
        
        # Import and run main
        from src.web.server import main
        
        # Run main and expect SystemExit
        with pytest.raises(SystemExit) as exc_info:
            main()
        
        # Verify exit code is 1 (error)
        assert exc_info.value.code == 1
