# Contributing

Thank you for improving this MLOps learning repository.

## Before You Start

1. Open an issue before substantial work so the approach can be discussed.
2. Create a focused branch with a descriptive name, such as
   `exercise/day-001-environment` or `project/model-serving`.
3. Keep pull requests limited to one exercise, project, or documentation topic.

## Where Changes Belong

- `100-days-of-mlops/`: daily exercises and their solutions. Use the course
  provider as the next directory and a zero-padded `day-###` directory below it.
- `projects/`: independently runnable end-to-end projects. Each project needs a
  README with setup, validation, architecture, and cleanup instructions.
- `learning/`: small experiments, tool notes, and focused examples that are not
  part of a day or project.
- `docs/`: repository-wide guidance and architecture decisions.
- `templates/`: reusable starter structures; keep them generic and documented.

## Content Expectations

- Never commit credentials, tokens, private data, trained model binaries, or
  generated experiment artifacts.
- Include prerequisites, commands to run, expected results, and cleanup steps.
- Pin or constrain dependencies when code is added.
- Run the relevant formatter, linter, test suite, or deployment validation and
  describe the result in the pull request.
- Use clear filenames and Markdown headings so material remains easy to find.

## Pull Requests

Describe the problem, the solution, how it was validated, and any infrastructure
cost or cleanup considerations. Link the related issue when one exists.

## Community

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).