"""Verify the rendered UI headers and AC source identifiers in Word PDFs."""
import os, json
from pathlib import Path
import pymupdf

root = Path(os.getenv('BA_QA_OUTPUT','artifacts/v0.3.2/final'))
counts = {}
for path in sorted((root/'documents').glob('*-*.pdf')):
    with pymupdf.open(path) as document:
        text = '\n'.join(page.get_text() for page in document)
    assert 'Tên trường' in text and 'conditions' in text, path
    counts[path.name] = {key: text.count(key) for key in ('ST\nT', 'conditio\nns', 'exceptio\nn')}
(root/'test-results/layout.json').write_text(json.dumps(counts,indent=2))
print(len(counts), 'PDF', sum(sum(v.values()) for v in counts.values()), 'broken labels')
assert len(counts)==60 and not any(sum(v.values()) for v in counts.values())
