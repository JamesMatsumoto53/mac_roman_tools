# mac_roman_tools

Decode and encode Mac Roman bytes, the default character set of classic
Mac OS, with an explicit choice about the bytes that have no standard
glyph.

```python
from mac_roman_tools import decode, encode, MacRomanError

# Normal text round-trips cleanly.
text = decode(b"Caf\x8e")          # "Café"
assert encode(text) == b"Caf\x8e"

# 0xF0 has no standard Mac Roman glyph. Strict mode refuses it.
try:
    decode(b"\xf0")
except MacRomanError as exc:
    print(exc)  # byte 0xF0 at offset 0 has no Mac Roman mapping

# Permissive mode uses the standard codec's private-use mapping instead.
assert len(decode(b"\xf0", errors="replace")) == 1
```

## Why this exists

Python already ships a `mac_roman` codec, and for the printable range it is
correct. The awkward part is that a handful of byte values were never given
a printable glyph in the Mac Roman variant most software used. The standard
codec maps them into the Unicode private use area, which means a decoder
that promises "this is text" can hand you a character no font will render.

This library wraps the standard codec rather than reimplementing the table.
The trade-off is deliberate: we do not invent a mapping for the unmapped
bytes, and we do not silently drop them. Instead the caller states up front
whether unmapped bytes are an error (`errors="strict"`, the default) or
acceptable (`errors="replace"`). That keeps the common case honest and the
legacy-data case possible.

## The edge you will hit

The unmapped byte is `0xF0`. In strict mode it raises `MacRomanError`; in
permissive mode it decodes to a private-use character and re-encodes back to
`0xF0`. If you have files from old Mac applications that used `0xF0` for
something specific, only you know what that something was, so we leave the
decision to you via `errors`.

## API

- `decode(data: bytes, errors: str = "strict") -> str`
- `encode(text: str, errors: str = "strict") -> bytes`
- `decode_bytes(data, *, strict: bool = True) -> str`
- `encode_str(text, *, strict: bool = True) -> bytes`
- `MacRomanError` — subclass of `ValueError`
- `UNMAPPED_BYTES` — a `frozenset` of the byte values with no standard glyph

`errors` accepts only `"strict"` and `"replace"`; any other value raises
`ValueError`.
