from __future__ import annotations


class Task:
    """Represent a project task with assignees and contributors."""

    _id_counter = 1
    allowed_statuses = {"pending", "in_progress", "complete"}

    def __init__(
        self,
        title: str,
        status: str = "pending",
        assigned_to: int | None = None,
        task_id: int | None = None,
        contributor_ids: list[int] | None = None,
    ) -> None:
        """Create a task and normalize relationship fields."""
        self._title = ""
        self._status = ""
        if task_id is None:
            self.id = self.__class__._id_counter
            self.__class__._id_counter += 1
        else:
            self.id = int(task_id)
            self.__class__._id_counter = max(self.__class__._id_counter, self.id + 1)
        self.title = title
        self.status = status
        self.assigned_to = int(assigned_to) if assigned_to is not None else None
        self._contributor_ids: list[int] = []
        self.contributor_ids = contributor_ids or []

    @property
    def title(self) -> str:
        """Return the task title."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Set the task title after trimming whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("task title cannot be empty")
        self._title = cleaned

    @property
    def status(self) -> str:
        """Return the task status."""
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        """Validate and set the task status."""
        cleaned = value.strip().lower()
        if cleaned not in self.allowed_statuses:
            raise ValueError(f"status must be one of {sorted(self.allowed_statuses)}")
        self._status = cleaned

    @property
    def contributor_ids(self) -> list[int]:
        """Return contributor IDs linked to the task."""
        return list(self._contributor_ids)

    @contributor_ids.setter
    def contributor_ids(self, values: list[int]) -> None:
        """Store unique contributor IDs as integers."""
        cleaned: list[int] = []
        for value in values:
            contributor_id = int(value)
            if contributor_id not in cleaned:
                cleaned.append(contributor_id)
        self._contributor_ids = cleaned

    def assign_to(self, user_id: int | None) -> None:
        """Assign the task to a user ID."""
        self.assigned_to = int(user_id) if user_id is not None else None

    def add_contributor(self, user_id: int) -> None:
        """Attach a contributor to the task."""
        user_id = int(user_id)
        if user_id not in self._contributor_ids:
            self._contributor_ids.append(user_id)

    def mark_complete(self) -> None:
        """Mark the task as complete."""
        self.status = "complete"

    def to_dict(self) -> dict:
        """Convert the task to a serializable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
            "contributor_ids": self.contributor_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create a task from serialized data."""
        return cls(
            title=data["title"],
            status=data.get("status", "pending"),
            assigned_to=data.get("assigned_to"),
            task_id=data["id"],
            contributor_ids=data.get("contributor_ids", []),
        )

    def __str__(self) -> str:
        """Return a readable task summary."""
        assigned = f"assigned to user {self.assigned_to}" if self.assigned_to is not None else "unassigned"
        return f"Task #{self.id}: {self.title} [{self.status}] ({assigned})"
