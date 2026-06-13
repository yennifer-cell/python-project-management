from __future__ import annotations

from rich.table import Table

from project_tracker.models import Project, Task, User


def build_user_table(users: list[User]) -> Table:
    """Build a rich table for user output."""
    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("Projects", justify="right")
    for user in users:
        table.add_row(str(user.id), user.name, user.email or "-", str(len(user.project_ids)))
    return table


def build_project_table(projects: list[Project], users_by_id: dict[int, User]) -> Table:
    """Build a rich table for project output."""
    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="right")
    for project in projects:
        owner = users_by_id.get(project.owner_user_id).name if project.owner_user_id in users_by_id else "-"
        due_date = project.due_date or "-"
        table.add_row(str(project.id), project.title, owner, due_date, str(len(project.task_ids)))
    return table


def build_task_table(tasks: list[Task], users_by_id: dict[int, User]) -> Table:
    """Build a rich table for task output."""
    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Assigned To")
    table.add_column("Contributors", justify="right")
    for task in tasks:
        assigned = users_by_id.get(task.assigned_to).name if task.assigned_to in users_by_id else "-"
        table.add_row(str(task.id), task.title, task.status, assigned, str(len(task.contributor_ids)))
    return table
