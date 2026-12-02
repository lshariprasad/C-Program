# Contributing

This repository collects standalone C programming exercises and small learning examples.

## Suggested changes

- Keep each contribution focused on one exercise or one clearly related topic.
- Preserve existing exercise files and directory names; do not remove or rename historical examples.
- Prefer standard C and explain any compiler-specific extensions.
- Keep input constraints, expected output, and important edge cases in comments or accompanying documentation.
- Do not include personal data, credentials, or unrelated generated files.

## Verification

1. Compile the changed source file independently with a C compiler, for example:
   `cc -std=c11 -Wall -Wextra -pedantic path/to/example.c -o /tmp/example`.
2. Run representative inputs and check the expected output.
3. Record the compiler name/version and test inputs in the pull request.
4. If the code was not compiled or run, state that explicitly rather than claiming it passed.
5. Keep README local links valid; the repository documentation workflow checks them.

## Pull requests

Describe the concept covered, the files changed, the exact compile/run commands, and any limitations.
