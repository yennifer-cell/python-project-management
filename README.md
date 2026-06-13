# Python Project Management CLI

A command-line project tracker for managing users, projects, and tasks with JSON persistence and a clean terminal UI.

## Features

- Create and list users.
- Create projects for a user and list the projects assigned to that user.
- Create tasks for projects, assign contributors, and mark tasks complete.
- Persist all data locally in JSON.
- Render readable tables in the terminal with `rich`.

## Setup

1. Create or activate a Python 3.10+ environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the CLI help:
   ```bash
   python main.py --help
   ```

## Data File

The CLI stores data in `data/project_data.json` by default. You can point commands at a different file with `--data-file`.

## CLI Examples

```bash
python main.py add-user --name "Alex" --email alex@example.com
python main.py list-users
python main.py add-project --user "Alex" --title "CLI Tool" --description "Command line tracker" --due-date 2026-07-01
python main.py list-projects --user "Alex"
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py complete-task --project "CLI Tool" --task "Implement add-task"
python main.py add-contributor --project "CLI Tool" --task "Implement add-task" --user "Alex"
python main.py search-projects --user "Alex" --query "CLI"
```

## Testing

Run the test suite with:

```bash
pytest
```

## Known Issues

- User and project lookup is based on case-insensitive exact matches, so duplicate names or titles can be ambiguous.
- Data is stored in a single JSON file, so manual edits should preserve the expected schema.
