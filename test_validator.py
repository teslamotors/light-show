import io
import struct
import unittest

from validator import ValidationError, validate


def sequence(step_time):
    # One 48-channel frame after a 32-byte uncompressed FSEQ v2 header.
    header = bytearray(32)
    struct.pack_into("<4sHBBHIIB", header, 0, b"PSEQ", 32, 0, 2, 32, 48, 1, step_time)
    return io.BytesIO(header + bytes(48))


class FrameIntervalTest(unittest.TestCase):
    def test_supported_intervals(self):
        for interval in (15, 20, 100):
            with self.subTest(interval=interval):
                self.assertEqual(validate(sequence(interval)).step_time, interval)

    def test_unsupported_intervals(self):
        for interval in (14, 101, 255):
            with self.subTest(interval=interval), self.assertRaises(ValidationError):
                validate(sequence(interval))
