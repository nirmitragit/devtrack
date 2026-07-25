from abc import ABC, abstractmethod

VALID_STATUSES = {'open', 'in_progress', 'resolved', 'closed'}
VALID_PRIORITIES = {'low', 'medium', 'high', 'critical'}


class BaseEntity(ABC):
    """Abstract base class shared by Reporter and Issue."""

    @abstractmethod
    def validate(self):
        """Subclasses must implement their own validation rules."""
        pass

    def to_dict(self):
        """Convert the object's instance attributes into a plain dict,
        suitable for JSON serialization."""
        return {
            key: value
            for key, value in self.__dict__.items()
        }


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if not self.name:
            raise ValueError('Name cannot be empty')
        if not self.email or '@' not in self.email:
            raise ValueError('Invalid email')
        if not self.team:
            raise ValueError('Team cannot be empty')


class Issue(BaseEntity):
    def __init__(self, id, title, description, status, priority, reporter_id, created_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id
        if created_at is not None:
            self.created_at = created_at

    def validate(self):
        if not self.title:
            raise ValueError('Title cannot be empty')
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{self.status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}"
            )
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{self.priority}'. Must be one of: {', '.join(sorted(VALID_PRIORITIES))}"
            )
        if self.reporter_id is None:
            raise ValueError('reporter_id cannot be empty')

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
