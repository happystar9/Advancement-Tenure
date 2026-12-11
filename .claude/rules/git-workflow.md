# Git Workflow

## Branching

- Create a new branch per task
- Never go more than one branch away from main
- Delete the branch after the PR is merged

## Pull Requests

- Submit a PR when a task is first thought to be complete
- Open a PR for every new task
- Merge with squash and merge

### PR Checklist

A PR is ready to merge when it meets all of the following:

- Code is simple to understand
- All team members have approved the PR
- CI pipeline passes (build, tests, lint)
- Meets the task acceptance criteria
- Has new tests if the task required new logic
- Design language is consistent with the rest of the UI (if applicable)
- Code style is consistent with the rest of the codebase
