#!/usr/bin/env python3
import unittest

from audit_target_elf import parse_symbols


class QnxReadelfSymbolTests(unittest.TestCase):
    def test_undefined_import_stays_import(self):
        imports, exports = parse_symbols(
            "  15: 00102500 0 FUNC GLOBAL DEFAULT UND clock_gettime"
        )
        self.assertEqual([row["name"] for row in imports], ["clock_gettime"])
        self.assertEqual(exports, [])

    def test_stripped_qnx_bad_section_index_is_export(self):
        imports, exports = parse_symbols(
            "  19: 0001cea0 72 FUNC GLOBAL DEFAULT bad section index[  8] clock_gettime"
        )
        self.assertEqual(imports, [])
        self.assertEqual([row["name"] for row in exports], ["clock_gettime"])

    def test_versioned_socket_import_is_preserved(self):
        imports, exports = parse_symbols(
            "   7: 001024a0 0 FUNC GLOBAL DEFAULT UND getaddrinfo@libsocket.so.2 (2)"
        )
        self.assertEqual(imports[0]["name"], "getaddrinfo")
        self.assertEqual(imports[0]["version"], "libsocket.so.2")
        self.assertEqual(exports, [])


if __name__ == "__main__":
    unittest.main()
