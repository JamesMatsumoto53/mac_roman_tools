import unittest

from mac_roman_tools import (
    MacRomanError,
    UNMAPPED_BYTES,
    decode,
    decode_bytes,
    encode,
    encode_str,
)


class DecodeTests(unittest.TestCase):
    def test_ascii_roundtrip(self):
        self.assertEqual(decode_bytes(b"Hello, world!"), "Hello, world!")

    def test_high_bytes_match_standard_codec(self):
        # 0xA5 is the bullet character in Mac Roman; 0x8E is e-acute.
        self.assertEqual(decode_bytes(b"\xa5"), "\u2022")
        self.assertEqual(decode_bytes(b"\x8e"), "\u00e9")

    def test_empty_input(self):
        self.assertEqual(decode_bytes(b""), "")

    def test_strict_rejects_unmapped_byte(self):
        with self.assertRaises(MacRomanError):
            decode_bytes(b"\xf0")

    def test_strict_error_reports_offset(self):
        with self.assertRaises(MacRomanError) as ctx:
            decode_bytes(b"ab\xf0cd")
        self.assertIn("offset 2", str(ctx.exception))

    def test_permissive_accepts_unmapped_byte(self):
        # The standard codec maps 0xF0 to a private use character. We do not
        # assert which one, only that it decodes without raising.
        result = decode_bytes(b"\xf0", strict=False)
        self.assertEqual(len(result), 1)

    def test_permissive_roundtrips_unmapped_byte(self):
        raw = b"\xf0"
        self.assertEqual(encode_str(decode_bytes(raw, strict=False)), raw)

    def test_bytearray_accepted(self):
        self.assertEqual(decode_bytes(bytearray(b"A")), "A")

    def test_memoryview_accepted(self):
        self.assertEqual(decode_bytes(memoryview(b"A")), "A")

    def test_non_bytes_rejected(self):
        with self.assertRaises(TypeError):
            decode_bytes("not bytes")  # type: ignore[arg-type]

    def test_decode_helper_strict(self):
        with self.assertRaises(MacRomanError):
            decode(b"\xf0", errors="strict")

    def test_decode_helper_replace(self):
        self.assertEqual(len(decode(b"\xf0", errors="replace")), 1)

    def test_decode_helper_unknown_handler(self):
        with self.assertRaises(ValueError):
            decode(b"A", errors="ignore")

    def test_unmapped_bytes_is_frozenset(self):
        self.assertIsInstance(UNMAPPED_BYTES, frozenset)
        self.assertIn(0xF0, UNMAPPED_BYTES)


class EncodeTests(unittest.TestCase):
    def test_ascii_roundtrip(self):
        self.assertEqual(encode_str("Hello"), b"Hello")

    def test_high_characters(self):
        self.assertEqual(encode_str("\u2022"), b"\xa5")
        self.assertEqual(encode_str("\u00e9"), b"\x8e")

    def test_empty_string(self):
        self.assertEqual(encode_str(""), b"")

    def test_strict_rejects_unencodable(self):
        with self.assertRaises(MacRomanError):
            encode_str("\u4e2d")  # CJK ideograph

    def test_replace_substitutes_question_mark(self):
        self.assertEqual(encode_str("\u4e2d", strict=False), b"?")

    def test_encode_helper_strict(self):
        with self.assertRaises(MacRomanError):
            encode("\u4e2d", errors="strict")

    def test_encode_helper_replace(self):
        self.assertEqual(encode("\u4e2d", errors="replace"), b"?")

    def test_encode_helper_unknown_handler(self):
        with self.assertRaises(ValueError):
            encode("A", errors="ignore")

    def test_non_str_rejected(self):
        with self.assertRaises(TypeError):
            encode_str(b"bytes")  # type: ignore[arg-type]

    def test_roundtrip_full_byte_range(self):
        # Every byte except the unmapped one should survive a decode/encode
        # round trip in permissive mode.
        raw = bytes(b for b in range(256) if b not in UNMAPPED_BYTES)
        self.assertEqual(encode_str(decode_bytes(raw, strict=False)), raw)


if __name__ == "__main__":
    unittest.main()
