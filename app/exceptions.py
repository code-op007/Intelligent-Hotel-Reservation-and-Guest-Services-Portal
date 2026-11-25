"""Custom application exception hierarchy for hotel portal backend."""


class AppException(Exception):
    """Base application exception."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class EntityNotFoundError(AppException):
    """Raised when an entity is not found in the database."""

    pass


class ForeignKeyConstraintViolationError(AppException):
    """Raised when a foreign key constraint prevents deletion or update (ON DELETE RESTRICT)."""

    pass


class DuplicateEntryError(AppException):
    """Raised when a unique constraint or primary key collision occurs."""

    pass
