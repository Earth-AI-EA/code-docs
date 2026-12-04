# project.json

Any text can be a plain string, or one string per language: `{"en": "Start", "ko": "시작"}`.

```json
{
  "title": "Sensor Node",
  "subtitle": "Firmware 0.1",
  "languages": ["en", "ko"],
  "verified": "Read the code only. Not built or run.",
  "top": "overview",
  "diagrams": {
    "overview": {
      "kind": "state",
      "title": "Overview",
      "nodes": [
        {"id": "boot", "title": "Boot", "lines": ["entry: start clocks"],
         "code": {"file": "main.c", "find": "int main(void)"}},
        {"id": "run", "title": "Run", "child": "run_fn",
         "code": {"file": "main.c", "find": "while (1)"}, "final": true}
      ],
      "edges": [{"from": "boot", "to": "run", "label": "init done"}]
    },
    "run_fn": {"kind": "flow", "title": "read_sensor()", "nodes": [], "edges": []}
  },
  "gaps": ["The meaning of status bit 3 was not found in the code."]
}
```

Node fields

| Field | Meaning |
|---|---|
| `id` | unique inside the diagram |
| `title` | short name |
| `lines` | optional detail lines |
| `shape` | flowcharts only: `step` (default), `decision`, `end` |
| `child` | id of the diagram this block opens |
| `code` | `{"file": "path from the code folder", "find": "text on the first line"}`; add `"lines": 5` to highlight more lines |
| `no_code` | reason there is no source for this block |
| `final` | this block has no way out on purpose |

The first node of a diagram is where it starts.
