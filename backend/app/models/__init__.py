# Import every model so Alembic and Base.metadata can see them.
from app.models.application import Application
from app.models.interview import Interview
from app.models.resume import Resume
from app.models.user import User

__all__ = ["User", "Application", "Resume", "Interview"]
