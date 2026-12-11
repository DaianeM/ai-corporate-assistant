class AIServiceError(Exception):
    """Raised when the AI service cannot generate a response."""
    pass

class RetrievalServiceError(Exception):
    """Raised when document retrieval fails."""
    pass
