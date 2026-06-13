from project_tracker.models import Project, Task, User


def test_user_tracks_project_ids() -> None:
    user = User("Alex", "alex@example.com")
    user.add_project(10)
    user.add_project(10)

    assert user.id == 1
    assert user.project_ids == [10]
    assert "Alex" in str(user)


def test_project_validates_and_serializes() -> None:
    project = Project("CLI Tool", "Build a CLI", "2026-07-01", owner_user_id=1)
    project.add_task(7)
    project.add_contributor(2)

    payload = project.to_dict()

    assert payload["title"] == "CLI Tool"
    assert payload["task_ids"] == [7]
    assert payload["contributor_ids"] == [2]
    assert "CLI Tool" in str(project)


def test_task_status_updates() -> None:
    task = Task("Implement CLI")
    task.add_contributor(3)
    task.mark_complete()

    assert task.status == "complete"
    assert task.contributor_ids == [3]
    assert "complete" in str(task)
