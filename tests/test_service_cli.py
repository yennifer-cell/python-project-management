from project_tracker.cli import main
from project_tracker.service import ProjectManager


def test_manager_creates_related_objects(tmp_path) -> None:
    data_file = tmp_path / "tracker.json"
    manager = ProjectManager(data_file)

    user = manager.add_user("Alex", "alex@example.com")
    project = manager.add_project("Alex", "CLI Tool", "Build a command line app", "2026-07-01")
    task = manager.add_task("CLI Tool", "Implement add-task", "Alex")
    manager.add_contributor("CLI Tool", "Implement add-task", "Alex")
    completed = manager.complete_task("CLI Tool", "Implement add-task")

    assert user.project_ids == [project.id]
    assert manager.list_projects("Alex")[0].title == "CLI Tool"
    assert task.id in project.task_ids
    assert completed.status == "complete"
    assert manager.list_tasks("CLI Tool")[0].contributor_ids == [user.id]


def test_cli_add_user_and_list_users(tmp_path, capsys) -> None:
    data_file = tmp_path / "tracker.json"

    assert main(["--data-file", str(data_file), "add-user", "--name", "Alex", "--email", "alex@example.com"]) == 0
    assert main(["--data-file", str(data_file), "list-users"]) == 0

    output = capsys.readouterr().out
    assert "Alex" in output
    assert "Users" in output
