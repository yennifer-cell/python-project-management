from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console

from project_tracker.service import ProjectManager
from project_tracker.utils import build_project_table, build_task_table, build_user_table

DEFAULT_DATA_FILE = Path("data/project_data.json")
console = Console()


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser and subcommands."""
    parser = argparse.ArgumentParser(description="Manage users, projects, and tasks from the command line.")
    parser.add_argument(
        "--data-file",
        default=str(DEFAULT_DATA_FILE),
        help="Path to the JSON data file used for persistence.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    user_parser = subparsers.add_parser("add-user", help="Create a new user.")
    user_parser.add_argument("--name", required=True)
    user_parser.add_argument("--email", default="")

    subparsers.add_parser("list-users", help="Show all users.")

    project_parser = subparsers.add_parser("add-project", help="Create a project for a user.")
    project_parser.add_argument("--user", required=True, help="User name, email, or ID.")
    project_parser.add_argument("--title", required=True)
    project_parser.add_argument("--description", default="")
    project_parser.add_argument("--due-date", default="", help="ISO date such as 2026-07-01.")

    list_projects_parser = subparsers.add_parser("list-projects", help="Show projects.")
    list_projects_parser.add_argument("--user", help="Filter projects by user name, email, or ID.")

    search_projects_parser = subparsers.add_parser("search-projects", help="Search projects by text.")
    search_projects_parser.add_argument("--query", required=True)
    search_projects_parser.add_argument("--user", help="Limit the search to one user.")

    task_parser = subparsers.add_parser("add-task", help="Create a task for a project.")
    task_parser.add_argument("--project", required=True, help="Project title or ID.")
    task_parser.add_argument("--title", required=True)
    task_parser.add_argument("--assigned-to", help="User name, email, or ID.")

    list_tasks_parser = subparsers.add_parser("list-tasks", help="Show tasks for a project.")
    list_tasks_parser.add_argument("--project", required=True, help="Project title or ID.")

    complete_task_parser = subparsers.add_parser("complete-task", help="Mark a task complete.")
    complete_task_parser.add_argument("--project", required=True, help="Project title or ID.")
    complete_task_parser.add_argument("--task", required=True, help="Task title or ID.")

    contributor_parser = subparsers.add_parser("add-contributor", help="Add a contributor to a task.")
    contributor_parser.add_argument("--project", required=True, help="Project title or ID.")
    contributor_parser.add_argument("--task", required=True, help="Task title or ID.")
    contributor_parser.add_argument("--user", required=True, help="User name, email, or ID.")

    return parser


def _print_users(manager: ProjectManager) -> None:
    """Render users in a table."""
    console.print(build_user_table(manager.list_users()))


def _print_projects(manager: ProjectManager, user_ref: str | None = None, query: str | None = None) -> None:
    """Render projects in a table."""
    projects = manager.search_projects(query, user_ref) if query is not None else manager.list_projects(user_ref)
    console.print(build_project_table(projects, manager.users))


def _print_tasks(manager: ProjectManager, project_ref: str) -> None:
    """Render tasks in a table."""
    console.print(build_task_table(manager.list_tasks(project_ref), manager.users))


def dispatch(args: argparse.Namespace, manager: ProjectManager) -> int:
    """Dispatch a parsed command to the tracker service."""
    if args.command == "add-user":
        user = manager.add_user(args.name, args.email)
        console.print(f"Added user {user.name} with ID {user.id}.")
        return 0
    if args.command == "list-users":
        _print_users(manager)
        return 0
    if args.command == "add-project":
        project = manager.add_project(args.user, args.title, args.description, args.due_date)
        console.print(f"Added project {project.title} with ID {project.id}.")
        return 0
    if args.command == "list-projects":
        _print_projects(manager, args.user)
        return 0
    if args.command == "search-projects":
        _print_projects(manager, args.user, args.query)
        return 0
    if args.command == "add-task":
        task = manager.add_task(args.project, args.title, args.assigned_to)
        console.print(f"Added task {task.title} with ID {task.id}.")
        return 0
    if args.command == "list-tasks":
        _print_tasks(manager, args.project)
        return 0
    if args.command == "complete-task":
        task = manager.complete_task(args.project, args.task)
        console.print(f"Marked task {task.title} as complete.")
        return 0
    if args.command == "add-contributor":
        task = manager.add_contributor(args.project, args.task, args.user)
        console.print(f"Added contributor to task {task.title}.")
        return 0
    raise ValueError(f"Unsupported command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        manager = ProjectManager(args.data_file)
        return dispatch(args, manager)
    except (LookupError, ValueError) as exc:
        console.print(f"[red]{exc}[/red]")
        return 1
