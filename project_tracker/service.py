from __future__ import annotations

from pathlib import Path

from project_tracker.models import Project, Task, User
from project_tracker.storage import JSONDataStore
from project_tracker.utils import parse_lookup_value


class ProjectManager:
    """Coordinate users, projects, tasks, and persistence."""

    def __init__(self, data_file: str | Path) -> None:
        """Load tracker data from the configured JSON file."""
        self.store = JSONDataStore(data_file)
        self.users: dict[int, User] = {}
        self.projects: dict[int, Project] = {}
        self.tasks: dict[int, Task] = {}
        self.load()

    def load(self) -> None:
        """Load all tracker objects from disk."""
        payload = self.store.load()
        self.users = {item["id"]: User.from_dict(item) for item in payload["users"]}
        self.projects = {item["id"]: Project.from_dict(item) for item in payload["projects"]}
        self.tasks = {item["id"]: Task.from_dict(item) for item in payload["tasks"]}
        self._sync_counters()

    def save(self) -> None:
        """Persist all tracker objects to disk."""
        self.store.save(
            {
                "users": [user.to_dict() for user in self.users.values()],
                "projects": [project.to_dict() for project in self.projects.values()],
                "tasks": [task.to_dict() for task in self.tasks.values()],
            }
        )

    def _sync_counters(self) -> None:
        """Keep model ID counters ahead of loaded IDs."""
        if self.users:
            User._id_counter = max(self.users) + 1
        else:
            User._id_counter = 1
        if self.projects:
            Project._id_counter = max(self.projects) + 1
        else:
            Project._id_counter = 1
        if self.tasks:
            Task._id_counter = max(self.tasks) + 1
        else:
            Task._id_counter = 1

    def _resolve_user(self, user_ref: int | str) -> User:
        """Find a user by ID, name, or email."""
        if isinstance(user_ref, int):
            user = self.users.get(user_ref)
            if user is None:
                raise LookupError(f"No user found for {user_ref}")
            return user
        lookup = str(user_ref).strip().lower()
        matches = [user for user in self.users.values() if user.name.lower() == lookup or user.email.lower() == lookup]
        if not matches:
            raise LookupError(f"No user found for {user_ref}")
        if len(matches) > 1:
            raise ValueError(f"More than one user matches {user_ref}")
        return matches[0]

    def _resolve_project(self, project_ref: int | str) -> Project:
        """Find a project by ID or title."""
        if isinstance(project_ref, int):
            project = self.projects.get(project_ref)
            if project is None:
                raise LookupError(f"No project found for {project_ref}")
            return project
        lookup = str(project_ref).strip().lower()
        matches = [project for project in self.projects.values() if project.title.lower() == lookup]
        if not matches:
            raise LookupError(f"No project found for {project_ref}")
        if len(matches) > 1:
            raise ValueError(f"More than one project matches {project_ref}")
        return matches[0]

    def _resolve_task(self, project: Project, task_ref: int | str) -> Task:
        """Find a task within a project by ID or title."""
        if isinstance(task_ref, int):
            task = self.tasks.get(task_ref)
            if task is None or task.id not in project.task_ids:
                raise LookupError(f"No task found for {task_ref}")
            return task
        lookup = str(task_ref).strip().lower()
        matches = [task for task in self.tasks.values() if task.id in project.task_ids and task.title.lower() == lookup]
        if not matches:
            raise LookupError(f"No task found for {task_ref}")
        if len(matches) > 1:
            raise ValueError(f"More than one task matches {task_ref}")
        return matches[0]

    def add_user(self, name: str, email: str = "") -> User:
        """Create a user and persist the change."""
        user = User(name=name, email=email)
        self.users[user.id] = user
        self.save()
        return user

    def list_users(self) -> list[User]:
        """Return all users sorted by ID."""
        return sorted(self.users.values(), key=lambda user: user.id)

    def add_project(
        self,
        user_ref: int | str,
        title: str,
        description: str = "",
        due_date: str = "",
    ) -> Project:
        """Create a project for a user and persist the change."""
        user = self._resolve_user(parse_lookup_value(str(user_ref)))
        project = Project(title=title, description=description, due_date=due_date, owner_user_id=user.id)
        project.add_contributor(user.id)
        user.add_project(project.id)
        self.projects[project.id] = project
        self.save()
        return project

    def list_projects(self, user_ref: int | str | None = None) -> list[Project]:
        """Return projects for one user or for the whole tracker."""
        if user_ref is None:
            return sorted(self.projects.values(), key=lambda project: project.id)
        user = self._resolve_user(parse_lookup_value(str(user_ref)))
        project_ids = set(user.project_ids)
        return [project for project in sorted(self.projects.values(), key=lambda item: item.id) if project.id in project_ids]

    def search_projects(self, query: str, user_ref: int | str | None = None) -> list[Project]:
        """Search projects by query and optionally scope them to a user."""
        scoped_projects = self.list_projects(user_ref)
        lookup = query.strip().lower()
        return [
            project
            for project in scoped_projects
            if lookup in project.title.lower() or lookup in project.description.lower()
        ]

    def add_task(
        self,
        project_ref: int | str,
        title: str,
        assigned_to: int | str | None = None,
    ) -> Task:
        """Create a task for a project and persist the change."""
        project = self._resolve_project(parse_lookup_value(str(project_ref)))
        assigned_user = self._resolve_user(parse_lookup_value(str(assigned_to))) if assigned_to is not None else None
        task = Task(title=title, assigned_to=assigned_user.id if assigned_user else None)
        if assigned_user is not None:
            task.add_contributor(assigned_user.id)
        project.add_task(task.id)
        self.tasks[task.id] = task
        self.save()
        return task

    def list_tasks(self, project_ref: int | str) -> list[Task]:
        """Return the tasks belonging to a project."""
        project = self._resolve_project(parse_lookup_value(str(project_ref)))
        tasks = [self.tasks[task_id] for task_id in project.task_ids if task_id in self.tasks]
        return sorted(tasks, key=lambda task: task.id)

    def complete_task(self, project_ref: int | str, task_ref: int | str) -> Task:
        """Mark a task as complete and persist the change."""
        project = self._resolve_project(parse_lookup_value(str(project_ref)))
        task = self._resolve_task(project, parse_lookup_value(str(task_ref)))
        task.mark_complete()
        self.save()
        return task

    def add_contributor(self, project_ref: int | str, task_ref: int | str, user_ref: int | str) -> Task:
        """Attach a contributor to a task and project."""
        project = self._resolve_project(parse_lookup_value(str(project_ref)))
        task = self._resolve_task(project, parse_lookup_value(str(task_ref)))
        user = self._resolve_user(parse_lookup_value(str(user_ref)))
        project.add_contributor(user.id)
        task.add_contributor(user.id)
        self.save()
        return task
