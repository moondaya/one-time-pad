import contextlib
import io
import os
import tempfile
import unittest

from one_time_pad import main, otp_operation, random_key, read_file, seed_key


class TestXor(unittest.TestCase):
    def test_known_example(self):
        self.assertEqual(otp_operation(b"\x0f\xf0\xaa", b"\xff\xff\xaa"), b"\xf0\x0f\x00")

    def test_round_trip_for_every_byte(self):
        data = bytes(range(256))
        key = random_key(len(data))
        self.assertEqual(otp_operation(otp_operation(data, key), key), data)

    def test_short_key_is_rejected(self):
        with self.assertRaises(ValueError):
            otp_operation(b"long message", b"short")

    def test_random_keys_differ_and_seed_keys_repeat(self):
        self.assertNotEqual(random_key(32), random_key(32))
        self.assertEqual(seed_key(32, "demo"), seed_key(32, "demo"))

    def test_reused_key_leaks_information(self):
        """With one key for two messages, the key cancels out: C1 xor C2 = M1 xor M2."""
        first, second = b"attack at dawn", b"defend at dusk"
        key = random_key(len(first))
        c1, c2 = otp_operation(first, key), otp_operation(second, key)
        self.assertEqual(otp_operation(c1, c2), otp_operation(first, second))


class TestFiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "note.txt")
        self.data = "Привіт!\r\nHello.\n".encode("utf-8")
        with open(self.path, "wb") as f:
            f.write(self.data)

    def run_main(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main(list(args))

    def test_encrypt_and_decrypt(self):
        self.assertEqual(self.run_main("encrypt", self.path), 0)
        self.assertNotEqual(read_file(self.path + ".otp"), self.data)
        self.assertEqual(self.run_main("decrypt", self.path + ".otp", "--key-file", self.path + ".key"), 0)
        self.assertEqual(read_file(self.path[:-4] + "_decrypted.txt"), self.data)

    def test_existing_key_is_never_replaced(self):
        self.run_main("encrypt", self.path)
        key = read_file(self.path + ".key")
        self.assertEqual(self.run_main("encrypt", self.path), 1)
        self.assertEqual(read_file(self.path + ".key"), key)

    def test_short_key_file_saves_nothing(self):
        short = self.path + ".short"
        with open(short, "wb") as f:
            f.write(b"abc")
        self.assertEqual(self.run_main("encrypt", self.path, "--key-file", short), 1)
        self.assertFalse(os.path.exists(self.path + ".otp"))

    def test_missing_file(self):
        self.assertEqual(self.run_main("encrypt", self.path + ".missing"), 1)


if __name__ == "__main__":
    unittest.main()
