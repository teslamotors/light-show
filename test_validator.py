"""Tests for validator.py.

Run with: python3 -m unittest test_validator -v
"""
import io
import struct
import unittest

import validator


def make_fseq(channels=48, frames=100, step_ms=25, start=32, compression=0, data_bytes=None, extra=b""):
    if data_bytes is None:
        data_bytes = channels * frames
    header = bytearray(start)
    header[0:4] = b"PSEQ"
    struct.pack_into("<HBB", header, 4, start, 0, 2)  # data offset, minor, major
    struct.pack_into("<IIB", header, 10, channels, frames, step_ms)
    header[20] = compression
    return io.BytesIO(bytes(header) + bytes(data_bytes) + extra)


class ValidateTests(unittest.TestCase):
    def test_complete_file_passes(self):
        result = validator.validate(make_fseq())
        self.assertEqual(result.frame_count, 100)
        self.assertEqual(result.step_time, 25)

    def test_trailing_padding_passes(self):
        validator.validate(make_fseq(extra=b"\x00" * 512))

    def test_missing_data_is_rejected(self):
        # Header says 100 frames of 48 channels, file carries no data at all.
        with self.assertRaises(validator.ValidationError):
            validator.validate(make_fseq(data_bytes=0))

    def test_short_data_is_rejected(self):
        # Half the data the header promises.
        with self.assertRaises(validator.ValidationError):
            validator.validate(make_fseq(data_bytes=48 * 50))

    def test_wrong_channel_count_is_rejected(self):
        with self.assertRaises(validator.ValidationError):
            validator.validate(make_fseq(channels=64))

    def test_compressed_file_is_rejected(self):
        with self.assertRaises(validator.ValidationError):
            validator.validate(make_fseq(compression=1))

    def test_zero_frames_is_rejected(self):
        with self.assertRaises(validator.ValidationError):
            validator.validate(make_fseq(frames=0, data_bytes=0))

    def test_repository_examples_pass(self):
        # Every show Tesla ships must still validate: this guards the new length
        # check against rejecting real xLights output.
        import glob
        import os

        root = os.path.dirname(os.path.abspath(__file__))
        files = sorted(glob.glob(os.path.join(root, "examples", "**", "*.fseq"), recursive=True))
        self.assertTrue(files, "no example shows found")
        for path in files:
            with open(path, "rb") as f:
                validator.validate(f)


if __name__ == "__main__":
    unittest.main()
