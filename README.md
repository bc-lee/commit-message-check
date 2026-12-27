# commit-message-check

Check the display width and allowed characters of UTF-8 Git commit messages.
The installed command needs Python 3.11 or later and has no runtime
dependencies.

## Run the checker

Install from a checkout using `python3 -m pip install .` in a virtual
environment. Pass a message file or pipe a message to standard input.

```sh
commit-message-check path/to/message.txt
git show -s --format=%B HEAD | commit-message-check
```

To count East Asian Ambiguous characters as two columns and apply the
character allowlist, run the checker with both options.

```sh
commit-message-check --ambiguous-width 2 --characters ascii-latin1-hangul \
  path/to/message.txt
```

To include the subject, trailers, and URLs in the width check, use
`--scope all`. To change the width limit, pass `--max-width N`.
`python3 -m commit_message_check` accepts the same arguments.

## Rules

- The default limit is 72 display columns. Body mode excludes the first
  line and a final paragraph that starts with a trailer such as `Refs: #123`
  and is separated by a blank line. It excludes an HTTP(S) URL through the
  next whitespace and counts the surrounding text and spaces. Width
  checks accept LF and CRLF line endings.
- Width measurement uses NFC normalization. East Asian Wide and Fullwidth
  characters count as two columns. East Asian Ambiguous characters count as
  one by default. Nonspacing and enclosing marks, format characters, and
  controls add no columns. Tabs advance to the next eight-column stop.
  This measures logical columns. Emoji sequences may render differently in
  an editor.
- The optional `ascii-latin1-hangul` profile checks the original text
  throughout the message, including URLs and trailers. It allows printable
  ASCII, Latin-1 letters in U+00C0–U+00D6, U+00D8–U+00F6, and U+00F8–U+00FF,
  Hangul Jamo in U+1100–U+11FF except U+115F and U+1160, Hangul syllables in
  U+AC00–U+D7A3, tabs, and LF. With this profile, CRLF line endings trigger
  a `U+000D` diagnostic for the carriage return. For example, `¡` is allowed
  under the default `any` profile and rejected under `ascii-latin1-hangul`.

The command checks the input as supplied. For messages edited from a Git
template, pass the final message text. Exit status is 0 on success, 1 for
a policy violation or invalid UTF-8, and 2 for an argument or I/O error.
Diagnostics include the input name and relevant line and column numbers.

## Develop

```sh
uv sync --locked
uv run --locked pre-commit run --all-files
uv run --locked python -m unittest discover -s tests
```
