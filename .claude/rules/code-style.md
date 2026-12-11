# Code Style

## File and Directory Naming

- Files and directories: kebab-case
- Test files: `*.test.js`
- No file over 350 lines (SQL init scripts are exempt)

## Variable Naming Javascript

- Variables: camelCase
- Booleans: prefix with `is`, `has`, or `should` (e.g. `isLoading`, `hasError`)
- Classes: PascalCase
- Class methods: camelCase
- Private class members: prefix with `#`
- Environment variables and global constants: UPPER_SNAKE_CASE
- Always initialize variables with `const`; use `let` only when reassignment is required

## Variable Naming Python

- Variables, function names, and function arguments: snake_case (e.g. `faculty_id`, `role_name`)
- Booleans: prefix with `is_`, `has_`, or `should_` (e.g. `is_loading`, `has_error`)
- Classes: PascalCase (e.g. `HttpError`, `AuditLog`)
- Class methods: snake_case
- Private functions and class members: prefix with `_` (e.g. `_prop`, `_execute`)
- Environment variables and global constants: UPPER_SNAKE_CASE (e.g. `JSON_BODY_LIMIT`)
- JSON field names that the frontend reads or sends stay camelCase (e.g. `facultyId`, `isUnusual`)

## Functions

- Use standard function declarations except for inline lambdas
- Prefer `async`/`await` over promise chains
- Functions should fit on screen by themselves; hard limit of 150 lines
- Black-box comments only: write descriptive function names instead of explaining internals
- Have the export default at the bottom, not in the function declaration

## Formatting

- Opening brace on the same line as the declaration:
  ```
  function doSomething() {
  }
  ```
- At least one blank line between functions and between logical steps within a function

## UI / CSS

- Buttons and other clickable elements must show `cursor: pointer` on hover

## Testing
- Frontend tests cover pure logic and a few critical render components only
- Frontend test files live in `frontend/tests/`
