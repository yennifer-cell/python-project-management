from __future__ import annotations

from datetime import date


class Project:
    """Represent a project and its task relationships."""

    _id_counter = 1

    def __init__(
        self,
        title: str,
        description: str = "",
        due_date: str = "",
        owner_user_id: int | None = None,
        project_id: int | None = None,
        task_ids: list[int] | None = None,
        contributor_ids: list[int] | None = None,
    ) -> None:
        """Create a project with validated metadata."""
        self._title = ""
        self._description = ""
        self._due_date = ""
        if project_id is None:
            self.id = self.__class__._id_counter
            self.__class__._id_counter += 1
        else:
            self.id = int(project_id)
            self.__class__._id_counter = max(self.__class__._id_counter, self.id + 1)
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner_user_id = int(owner_user_id) if owner_user_id is not None else None
        self._task_ids: list[int] = []
        self._contributor_ids: list[int] = []
        self.task_ids = task_ids or []
        self.contributor_ids = contributor_ids or []

    @property
    def title(self) -> str:
        """Return the project title."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Set the project title after trimming whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("project title cannot be empty")
        self._title = cleaned

    @property
    def description(self) -> str:
        """Return the project description."""
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        """Set the project description."""
        self._description = value.strip()

    @property
    def due_date(self) -> str:
        """Return the project due date in ISO format."""
        return self._due_date

    @due_date.setter
    def due_date(self, value: str) -> None:
        """Validate and set the project due date."""
        cleaned = value.strip()
        if cleaned:
            date.fromisoformat(cleaned)
        self._due_date = cleaned

    @property
    def task_ids(self) -> list[int]:
        """Return task IDs linked to the project."""
        return list(self._task_ids)

    @task_ids.setter
    def task_ids(self, values: list[int]) -> None:
        """Store unique task IDs as integers."""
        cleaned: list[int] = []
        for value in values:
            task_id = int(value)
            if task_id not in cleaned:
                cleaned.append(task_id)
        self._task_ids = cleaned

    @property
    def contributor_ids(self) -> list[int]:
        """Return contributor IDs linked to the project."""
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

    def add_task(self, task_id: int) -> None:
        """Attach a task to the project."""
        task_id = int(task_id)
        if task_id not in self._task_ids:
            self._task_ids.append(task_id)

    def add_contributor(self, user_id: int) -> None:
        """Attach a contributor to the project."""
        user_id = int(user_id)
        if user_id not in self._contributor_ids:
            self._contributor_ids.append(user_id)

    def to_dict(self) -> dict:
        """Convert the project to a serializable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_user_id": self.owner_user_id,
            "task_ids": self.task_ids,
            "contributor_ids": self.contributor_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Create a project from serialized data."""
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            owner_user_id=data.get("owner_user_id"),
            project_id=data["id"],
            task_ids=data.get("task_ids", []),
            contributor_ids=data.get("contributor_ids", []),
        )

    def __str__(self) -> str:
        """Return a readable project summary."""
        due = self.due_date or "no due date"
        return f"Project #{self.id}: {self.title} (due {due})"
