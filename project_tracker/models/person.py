from __future__ import annotations


class Person:
    """Base class for people in the tracker."""

    def __init__(self, name: str, email: str = "") -> None:
        """Create a person with a validated name and email."""
        self._name = ""
        self._email = ""
        self.name = name
        self.email = email

    @property
    def name(self) -> str:
        """Return the person's display name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Set the person's name after trimming whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name cannot be empty")
        self._name = cleaned

    @property
    def email(self) -> str:
        """Return the person's email address."""
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        """Set the person's email address with basic validation."""
        cleaned = value.strip()
        if cleaned and "@" not in cleaned:
            raise ValueError("email must contain '@'")
        self._email = cleaned

    def __str__(self) -> str:
        """Return a readable string representation."""
        if self.email:
            return f"{self.name} <{self.email}>"
        return self.name
