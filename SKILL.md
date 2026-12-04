---
name: code-docs
description: Turn a firmware or software code folder into one self-contained HTML document with state block diagrams, function flowcharts and a linked source viewer. Use when asked to document, explain or diagram a codebase.
---

# code-docs

Input: a folder of source code. Output: one HTML file that opens without a server.

You write `project.json`. The scripts do the rest. Do not write HTML by hand.

## Steps

1. Scan the folder:
   `python scripts/scan.py <code_folder> -o <work>/scan.json`
   Read the file list it prints, then read the real source files.
2. Find the entry point (`main`, `app_main`, `setup`/`loop`, a server start) and follow it.
3. Write `<work>/project.json` in the format of `schema/project.md`.
4. Build and check:
   `python scripts/build.py <work>/project.json <code_folder> -o <work>/<name>.html`
5. Fix every problem the build prints, then build again.
6. Open the HTML, look at every page, and report what is still unconfirmed.

## What goes in the document

- One top-level state block diagram: boot to the main loop, including error paths.
- A child diagram for each state that has real steps inside it.
- A flowchart for each function that matters (entry points, tasks, protocol and sensor code).
- Plain words in every box. The exact code stays in the source viewer.

## Rules

- Document only what the code does. Read the function before you describe it.
- Every block and flowchart node needs `code` (file and a text found in that file) or `no_code` (why there is none: hardware, boot ROM, container).
- Every state needs a way out. A state that never ends must say so with `"final": true`.
- Put the condition on the arrow, not in the box.
- If something is unclear or not found, write it in `gaps`. Never guess to fill a box.
- Never copy passwords, Wi-Fi names, keys or tokens into `project.json`. The scripts mask common patterns, but check the output yourself.
- Say whether the code was only read, or also built and run.
