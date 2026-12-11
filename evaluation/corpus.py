"""Measure exact repair and preservation on Universal Dependencies test text."""

import argparse
from pathlib import Path

from cases import Case, corrupt
from run import evaluate

CODEC_PAIRS = (
    ("cp1252",),
    ("latin1",),
    ("cp1252", "cp1252"),
    ("latin1", "latin1"),
    ("cp1252", "latin1"),
    ("latin1", "cp1252"),
)


def corpus_cases(path: Path) -> list[Case]:
    """Use original sentences and inject one reversible error per eligible mode."""
    rows = []
    prefix = "# text = "
    sentences = (
        line[len(prefix):]
        for line in path.read_text(encoding="utf-8").split("\n")
        if line.startswith(prefix)
    )
    for index, sentence in enumerate(sentences):
        rows.append(Case("Untouched", sentence, sentence))
        candidates = [
            (position, char) for position, char in enumerate(sentence)
            if not char.isascii() and char.isprintable() and char != "\ufffd"
        ]
        for codecs in CODEC_PAIRS:
            eligible = []
            for position, char in candidates:
                try:
                    damaged = corrupt(char, *codecs)
                except UnicodeDecodeError:
                    continue
                eligible.append((position, damaged))
            if eligible:
                position, damaged = eligible[index % len(eligible)]
                text = sentence[:position] + damaged + sentence[position + 1:]
                rows.append(Case(" → ".join(codecs), text, sentence))
    if not rows:
        raise ValueError(f"No CoNLL-U sentence text found in {path}")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpora", nargs="+", type=Path, metavar="CONLLU")
    for corpus in parser.parse_args().corpora:
        print(f"\n{corpus.name}")
        evaluate(corpus_cases(corpus))
