"""Repair reversible UTF-8 mojibake in already-decoded strings."""

import re

__all__ = ["repair"]

_LEAD = re.compile(r"[\u00c2-\u00f4](?=[^\x00-\x7f])")
_LATIN1_TAIL = {chr(byte): byte for byte in range(0x80, 0xC0)}
_CP1252_TAIL = {}
for _byte in range(0x80, 0xC0):
    try:
        _CP1252_TAIL[bytes([_byte]).decode("cp1252")] = _byte
    except UnicodeDecodeError:
        # Some decoders pass undefined CP1252 bytes through as C1 controls.
        _CP1252_TAIL[chr(_byte)] = _byte


def _width(lead: int) -> int:
    if 0xC2 <= lead <= 0xDF:
        return 2
    if 0xE0 <= lead <= 0xEF:
        return 3
    if 0xF0 <= lead <= 0xF4:
        return 4
    return 0


def _decode(lead: int, tail: str) -> str:
    # CP1252 retains every Latin-1 continuation character from A0 onwards.
    # A C1 control specific to Latin-1 rules out the CP1252 interpretation.
    table = _CP1252_TAIL if all(ch in _CP1252_TAIL for ch in tail) else _LATIN1_TAIL
    try:
        return bytes([lead, *(table[ch] for ch in tail)]).decode("utf-8")
    except (KeyError, UnicodeDecodeError):
        return ""


def _decode_at(text: str, start: int) -> tuple[str, int]:
    if start + 1 >= len(text) or ord(text[start + 1]) < 0x80:
        return "", start
    lead = ord(text[start])
    width = _width(lead)
    stop = start + width
    if not width or stop > len(text):
        return "", start
    return _decode(lead, text[start + 1:stop]), stop


def _printable(character: str) -> bool:
    return bool(character) and character.isprintable() and character != "\ufffd"


def _decode_twice(text: str, first: str, stop: int) -> tuple[str, int]:
    lead = ord(first)
    width = _width(lead)
    if not width:
        return "", stop
    tail = []
    for _ in range(width - 1):
        character, stop = _decode_at(text, stop)
        if character not in _LATIN1_TAIL and character not in _CP1252_TAIL:
            return "", stop
        tail.append(character)
    return _decode(lead, "".join(tail)), stop


def repair(text: str) -> str:
    """Undo up to two layers of Windows-1252 or Latin-1 UTF-8 mojibake.

    Literal text matching a valid corruption pattern can also be changed.
    """
    parts = []
    end = 0
    for match in _LEAD.finditer(text):
        start = match.start()
        if start < end:
            continue
        original, stop = _decode_at(text, start)
        if not original:
            continue
        inner, inner_stop = _decode_twice(text, original, stop)
        if _printable(inner):
            original, stop = inner, inner_stop
        if _printable(original):
            parts.extend((text[end:start], original))
            end = stop
    if not parts:
        return text
    parts.append(text[end:])
    return "".join(parts)
