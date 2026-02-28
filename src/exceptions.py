"""异常类定义"""


class WorkflowError(Exception):
    """工作流基础错误类"""
    pass


class ValidationError(WorkflowError):
    """验证错误"""
    pass


class NotFoundError(WorkflowError):
    """资源不存在错误"""
    pass


class NetworkError(WorkflowError):
    """网络连接错误"""
    pass


class ConfigurationError(WorkflowError):
    """配置错误（缺失或无效的配置）"""
    pass


class AIProviderError(WorkflowError):
    """AI服务错误"""
    
    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message)
        self.original_error = original_error


class StorageError(WorkflowError):
    """存储错误"""
    pass


# Exception to HTTP status code mapping
EXCEPTION_STATUS_CODES = {
    ValidationError: 400,
    NotFoundError: 404,
    ConfigurationError: 500,
    AIProviderError: 502,
    StorageError: 500,
    NetworkError: 503,
    WorkflowError: 500,
}


def get_status_code(exception: Exception) -> int:
    """Get HTTP status code for an exception
    
    Args:
        exception: The exception instance
        
    Returns:
        HTTP status code (defaults to 500 for unknown exceptions)
    """
    return EXCEPTION_STATUS_CODES.get(type(exception), 500)
