# tinyzmoji

Repair UTF-8 text that was accidentally decoded as Windows-1252 or Latin-1. tinyzmoji handles corrupt and clean spans in the same string, using only the Python standard library. Python 3.9 or later.

```sh
python -m pip install .
```

```python
from tinyzmoji import repair

repair("RelatÃ³rio — São Paulo")
# 'Relatório — São Paulo'
```

```sh
python -m tinyzmoji export.txt > repaired.txt
python -m tinyzmoji < export.txt > repaired.txt
```

The CLI reads UTF-8 from a file or stdin and writes UTF-8 to stdout. It preserves line endings, including CRLF. Pass original legacy-encoded bytes through the appropriate decoder before calling the library.

The scanner identifies candidate UTF-8 lead and continuation bytes in the already-decoded string. It reverses supported codec mappings locally and accepts valid printable Unicode scalars, including those recovered through two layers. ASCII layout and unrelated Unicode remain intact. The implementation ships without model weights, runtime dependencies, or network access.

A literal sequence like `Ã©` is indistinguishable from corrupted `é`. Keep the original when repairing documents that quote encoding artifacts or where exact fidelity matters. The decoder leaves unsupported encodings, incomplete sequences, controls, non-printable characters such as encoded nonbreaking spaces, and replacement-character artifacts outside its repair rules. Lost bytes cannot be recovered. This operation addresses codec mistakes in text and has no CSV-specific parsing.

## Reproduce the evaluation

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python evaluation/run.py
PYTHONPATH=src python evaluation/scalars.py
```

The evaluation compares exact string equality against identity, a whole-string round trip, and a fixed common-character table. It also times the library on clean and mixed text. See REPORT.md for measured results and limits.

The scalar check exhaustively verifies isolated printable non-ASCII character recovery across the six supported codec configurations.

To run the Portuguese corpus benchmark, pass the
[Universal Dependencies Portuguese Bosque test split](https://github.com/UniversalDependencies/UD_Portuguese-Bosque/blob/master/pt_bosque-ud-test.conllu)
in CoNLL-U format. The workspace copy used for the morning report is below.

```sh
PYTHONPATH=src python evaluation/corpus.py .verify/pt_bosque-ud-test.conllu
```

The script scores untouched sentences and injects one reversible error per
eligible codec configuration. The test file used for the report has SHA-256
`9a824650b7a02cf411f6e09b39e8fb423c85e1a5fb3a55b87e7f4c0c2ea5b3bb`.
