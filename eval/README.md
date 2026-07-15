# Evaluation dataset

Golden test cases for measuring formatting quality.

## File format

`cases.jsonl` — one JSON object per line.

| Field | Required | Description |
|-------|----------|-------------|
| `id` | yes | Stable identifier, e.g. `en-001` |
| `language` | yes | `en`, `sv`, or `fi` |
| `input` | yes | Raw speech-to-text style text |
| `expected` | no | Reference output; `null` for manual-only cases |
| `tags` | yes | Categories for filtering reports |
| `notes` | no | Reviewer guidance |

## Run evals

Requires Ollama with the configured model pulled:

```powershell
python eval/run.py
python eval/run.py --case en-001
```

Reports are written to `eval/runs/` (gitignored).

## Long-text examples

Ready-made request bodies for stress testing (~3,700+ characters):

- `eval/examples/manual-long-en.json`
- `eval/examples/manual-long-fi.json`
- `eval/examples/manual-long-sv.json`

Paste into `POST /format` in the API docs, or:

```powershell
curl -X POST "http://localhost:8000/format?include_meta=true" `
  -H "Content-Type: application/json" `
  -d "@eval/examples/manual-long-en.json"
```
