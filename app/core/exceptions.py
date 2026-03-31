"""
Domain Exceptions
"""


class OrchestratorError(Exception):
    """Base application exception."""

    def __init__(self, message: str, code: int = 500, internal_message: str = ""):
        self.message = message
        self.code = code
        self.internal_message = internal_message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, code={self.code})"


class InvalidRequestError(OrchestratorError):
    def __init__(
        self,
        message: str,
        param: str = "",
        code: int = 400,
        internal_message: str = "",
    ):
        super().__init__(message, code, internal_message)
        self.param = param


class ServiceUnavailableError(OrchestratorError):
    def __init__(
        self,
        message: str = "Service unavailable, please try again later.",
        code: int = 503,
        internal_message: str = "",
    ):
        super().__init__(message, code, internal_message)


class ModelNotLoadedError(OrchestratorError):
    def __init__(self):
        super().__init__("No model is currently loaded.", code=503)


class ModelLoadError(OrchestratorError):
    def __init__(self, model_name: str, reason: str = ""):
        message = f"Failed to load model '{model_name}'"
        if reason:
            message += f": {reason}"
        super().__init__(message, code=500)
