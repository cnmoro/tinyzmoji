"""Run with PYTHONPATH=src python evaluation/run.py from the repository root."""

import platform
from statistics import median
from time import perf_counter

from cases import challenges, generated
from tinyzmoji import repair


def global_roundtrip(text):
    for _ in range(2):
        for codec in ("cp1252", "latin1"):
            try:
                decoded = text.encode(codec).decode("utf-8")
            except UnicodeError:
                continue
            if decoded != text:
                text = decoded
                break
        else:
            break
    return text


COMMON = "áàâãäéêíóôõöúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº°£€—–“”‘’…"
REPLACEMENTS = {}
for character in COMMON:
    for legacy in ("latin1", "cp1252"):
        try:
            REPLACEMENTS[character.encode().decode(legacy)] = character
        except UnicodeDecodeError:
            continue


def common_table(text):
    for bad, good in REPLACEMENTS.items():
        text = text.replace(bad, good)
    return text


METHODS = {
    "Identity": lambda text: text,
    "Global": global_roundtrip,
    "Table": common_table,
    "tinyzmoji": repair,
}


def evaluate(cases):
    print("| Group | N | " + " | ".join(METHODS) + " |")
    print("|---|" + "---:|" * (len(METHODS) + 1))
    for group in dict.fromkeys(case.group for case in cases):
        rows = [case for case in cases if case.group == group]
        counts = [sum(method(case.damaged) == case.expected for case in rows)
                  for method in METHODS.values()]
        print(f"| {group} | {len(rows)} | " + " | ".join(map(str, counts)) + " |")


def benchmark():
    unit = "2026-12-10 | São Paulo | revisão do orçamento | ready ✅\n"
    damaged = unit.replace("revisão", "revisÃ£o").replace(" ✅", " â€”")
    print(f"\nPython {platform.python_version()}, {platform.machine()}, one process")
    for label, sample in (("clean", unit), ("mixed", damaged)):
        document = sample * (1_000_000 // len(sample.encode()))
        size = len(document.encode())
        times = []
        repair(document)
        for _ in range(9):
            start = perf_counter()
            repair(document)
            times.append(perf_counter() - start)
        duration = median(times)
        print(f"{label}: {size:,} UTF-8 bytes, {duration*1000:.2f} ms, "
              f"{size/1e6/duration:.1f} MB/s")


if __name__ == "__main__":
    print("Generated exact matches")
    evaluate(generated())
    print("\nChallenge exact matches")
    evaluate(challenges())
    benchmark()
