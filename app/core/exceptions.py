class AppException(Exception):
    """Base application exception with HTTP metadata."""

    def __init__(self, message: str, *, status_code: int = 400, code: str = "app_error") -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class ConfigurationError(AppException):
    def __init__(self, message: str = "Application configuration is incomplete.") -> None:
        super().__init__(message, status_code=503, code="configuration_error")


class WorkflowError(AppException):
    def __init__(self, message: str = "Workflow processing failed.") -> None:
        super().__init__(message, status_code=400, code="workflow_error")


class LLMServiceError(AppException):
    def __init__(self, message: str = "LLM service request failed.", *, status_code: int = 502) -> None:
        super().__init__(message, status_code=status_code, code="llm_service_error")


class RetryableLLMServiceError(LLMServiceError):
    def __init__(self, message: str = "Temporary LLM service failure.") -> None:
        super().__init__(message, status_code=503)
        self.code = "retryable_llm_service_error"
