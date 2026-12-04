# code-docs

An AI skill that turns a firmware or software folder into one HTML document:

- state block diagrams with child pages
- function flowcharts
- a source viewer that highlights the code behind each block
- a language switch (for example English and Korean)
- a "Not confirmed" list for anything the code did not answer

The AI reads the code and writes `project.json`. Python scripts check it against the source and build the page. The page needs no server, no internet and no third-party library.

## Use it

Put this folder in your agent's skills directory (for Claude Code: `~/.claude/skills/code-docs/`), then ask:

> Document the code in `path/to/project` with the code-docs skill.

## Try the example

```
python scripts/build.py examples/blink_node/project.json examples/blink_node/code -o blink_node.html
```

Python 3.9 or newer. No packages to install.

## Limits

- Secret masking covers common patterns only. Read the output before you share it, because it contains your source.
- Diagrams are laid out automatically and can need dragging on large pages.
- Blocks can be moved. Resizing, drawing new arrows and editing text in the page are not included.
- The build checks that each block points at text that exists. It cannot check that the description is right.

## License

MIT
