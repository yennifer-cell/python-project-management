from __future__ import annotations

from .person import Person


class User(Person):
    """Represent a tracker user who owns projects."""

    _id_counter = 1

    def __init__(
        self,
        name: str,
        email: str = "",
        user_id: int | None = None,
        project_ids: list[int] | None = None,
    ) -> None:
        """Create a user and hydrate project relationships."""
        super().__init__(name=name, email=email)
        if user_id is None:
            self.id = self.__class__._id_counter
            self.__class__._id_counter += 1
        else:
            self.id = int(user_id)
            self.__class__._id_counter = max(self.__class__._id_counter, self.id + 1)
        self._project_ids: list[int] = []
        self.project_ids = project_ids or []

    @property
    def project_ids(self) -> list[int]:
        """Return the IDs of projects assigned to the user."""
        return list(self._project_ids)

    @project_ids.setter
    def project_ids(self, values: list[int]) -> None:
        """Store unique project IDs as integers."""
        cleaned: list[int] = []
        for value in values:
            project_id = int(value)
            if project_id not in cleaned:
                cleaned.append(project_id)
        self._project_ids = cleaned

    def add_project(self, project_id: int) -> None:
        """Attach a project to the user."""
        project_id = int(project_id)
        if project_id not in self._project_ids:
            self._project_ids.append(project_id)

    def to_dict(self) -> dict:
        """Convert the user to a serializable dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create a user from serialized data."""
        return cls(
            name=data["name"],
            email=data.get("email", ""),
            user_id=data["id"],
            project_ids=data.get("project_ids", []),
        )

    def __str__(self) -> str:
        """Return a short summary for CLI output."""
        project_count = len(self.project_ids)
        return f"User #{self.id}: {self.name} ({project_count} project{'s' if project_count != 1 else ''})"
