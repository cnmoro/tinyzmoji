"""Check recovery of every supported non-ASCII scalar in isolation."""

from itertools import product

from tinyzmoji import repair


def cp1252_character(byte: int) -> str:
    try:
        return bytes([byte]).decode("cp1252")
    except UnicodeDecodeError:
        return chr(byte)


CP1252 = tuple(map(cp1252_character, range(256)))


def corrupt(text: str, codec: str) -> str:
    data = text.encode("utf-8")
    if codec == "latin1":
        return data.decode("latin1")
    return "".join(CP1252[byte] for byte in data)


def main() -> int:
    codecs = ("cp1252", "latin1")
    layers_to_check = [(codec,) for codec in codecs] + list(product(codecs, repeat=2))
    scalars = [
        character
        for character in map(chr, range(128, 0x110000))
        if character.isprintable() and character != "\ufffd"
    ]
    total_failures = 0
    for layers in layers_to_check:
        failures = 0
        for original in scalars:
            damaged = original
            for codec in layers:
                damaged = corrupt(damaged, codec)
            if repair(damaged) != original:
                if failures < 3:
                    print(f"Failed {layers} for U+{ord(original):04X}")
                failures += 1
        print(f"{' -> '.join(layers)}: {len(scalars) - failures}/{len(scalars)}")
        total_failures += failures
    return int(total_failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
