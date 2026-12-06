"""Core Mac Roman decoding and encoding.

We deliberately do not reimplement the Mac Roman table. Python's built-in
``mac_roman`` codec is authoritative for the 0x80-0xFF range, and the ASCII
range is identical to ASCII. What we add is:

* A strict mode that raises :class:`MacRomanError` on bytes that have no
  standard mapping, instead of silently producing private-use characters.
* A permissive mode that mirrors the round-trip behaviour of the standard
  codec, so data written by old Mac applications can still be recovered.
* A stable, documented set of the bytes that behave differently, so callers
  can make an informed choice.

The bytes in :data:`UNMAPPED_BYTES` are the ones classic Mac OS did not
assign a printable glyph to in the Mac Roman variant that most software
used. The standard Python codec maps them to the Unicode private use area
(U+F8FF and friends). We keep that behaviour in permissive mode because
losing data is worse than producing a character the caller may not expect.
"""

from __future__ import annotations

from typing import Final


class MacRomanError(ValueError):
    """Raised when a byte or character cannot be represented in Mac Roman."""


# Bytes that the standard ``mac_roman`` codec maps to Unicode private use
# characters rather than to a real glyph. Kept as a frozenset so callers can
# check membership cheaply and so accidental mutation is impossible.
UNMAPPED_BYTES: Final[frozenset[int]] = frozenset({0xF0})


def decode_bytes(data: bytes, *, strict: bool = True) -> str:
    """Decode ``data`` from Mac Roman to a Python string.

    Parameters
    ----------
    data:
        Bytes to decode.
    strict:
        When true (the default), a byte in :data:`UNMAPPED_BYTES` raises
        :class:`MacRomanError`. When false, the standard codec's permissive
        mapping is used and no error is raised for those bytes.

    Raises
    ------
    MacRomanError
        If ``strict`` is true and ``data`` contains an unmapped byte.
    TypeError
        If ``data`` is not bytes-like.
    """
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("decode_bytes expects a bytes-like object")
    raw = bytes(data)
    if strict:
        for index, byte in enumerate(raw):
            if byte in UNMAPPED_BYTES:
                raise MacRomanError(
                    f"byte 0x{byte:02X} at offset {index} has no Mac Roman mapping"
                )
    # The standard codec never fails for any byte value in 0x00-0xFF, so the
    # permissive path is total. We still catch UnicodeDecodeError defensively
    # in case the codec is unavailable on an exotic build.
    try:
        return raw.decode("mac_roman")
    except UnicodeDecodeError as exc:  # pragma: no cover - defensive
        raise MacRomanError(str(exc)) from exc


def encode_str(text: str, *, strict: bool = True) -> bytes:
    """Encode ``text`` from a Python string to Mac Roman bytes.

    Parameters
    ----------
    text:
        String to encode.
    strict:
        When true (the default), any character that has no Mac Roman
        representation raises :class:`MacRomanError`. When false, such
        characters are replaced with ``?`` (0x3F), matching the standard
        codec's ``replace`` error handler.

    Raises
    ------
    MacRomanError
        If ``strict`` is true and ``text`` contains an unencodable character.
    TypeError
        If ``text`` is not a string.
    """
    if not isinstance(text, str):
        raise TypeError("encode_str expects a str")
    if strict:
        try:
            return text.encode("mac_roman", "strict")
        except UnicodeEncodeError as exc:
            raise MacRomanError(str(exc)) from exc
    return text.encode("mac_roman", "replace")


def decode(data: bytes, errors: str = "strict") -> str:
    """Decode Mac Roman bytes with a familiar ``errors`` argument.

    This is the convenience entry point. ``errors`` accepts the two values
    that make sense for a single-byte legacy codec:

    * ``"strict"`` -- raise :class:`MacRomanError` on unmapped bytes.
    * ``"replace"`` -- substitute the codec's permissive mapping.

    Anything else raises :class:`ValueError`. We do not accept the full set
    of Python codec error handlers because the only meaningful distinction
    for Mac Roman is whether unmapped bytes are tolerated.
    """
    if errors == "strict":
        return decode_bytes(data, strict=True)
    if errors == "replace":
        return decode_bytes(data, strict=False)
    raise ValueError(f"unsupported errors handler: {errors!r}")


def encode(text: str, errors: str = "strict") -> bytes:
    """Encode a string to Mac Roman bytes with an ``errors`` argument.

    ``"strict"`` raises :class:`MacRomanError` on unencodable characters;
    ``"replace"`` substitutes ``?``. Any other value raises
    :class:`ValueError`.
    """
    if errors == "strict":
        return encode_str(text, strict=True)
    if errors == "replace":
        return encode_str(text, strict=False)
    raise ValueError(f"unsupported errors handler: {errors!r}")
