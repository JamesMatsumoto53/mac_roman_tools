"""Mac Roman codec helpers.

Mac Roman is the legacy encoding used by classic Mac OS (pre-OS X). It is a
single-byte encoding covering most Western European languages. Python's
standard codec ``mac_roman`` exists, but it silently maps some bytes to the
private-use area and replaces unknown bytes with ``?`` on encode. This
package wraps the codec with explicit, documented behaviour for the bytes
that classic Mac OS treated specially.
"""

from .core import (
    MacRomanError,
    decode,
    encode,
    decode_bytes,
    encode_str,
    UNMAPPED_BYTES,
)

__all__ = [
    "MacRomanError",
    "decode",
    "encode",
    "decode_bytes",
    "encode_str",
    "UNMAPPED_BYTES",
]
