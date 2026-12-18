#!/usr/bin/env python3
"""Build two .fseq files: one complete, one with the data section missing.

Both carry a valid FSEQ v2 header. The second cannot possibly hold the frames it
claims, because the file ends right after the header.
"""
import struct

CHANNELS = 48
FRAMES = 100
STEP_MS = 25
START = 32


def header(channels=CHANNELS, frames=FRAMES, step=STEP_MS, start=START, compression=0):
    h = bytearray(start)
    h[0:4] = b"PSEQ"
    struct.pack_into("<HBB", h, 4, start, 0, 2)  # data offset, minor, major
    struct.pack_into("<IIB", h, 10, channels, frames, step)
    h[20] = compression
    return bytes(h)


def write(path, with_data=True):
    body = bytes(channels_needed()) if with_data else b""
    with open(path, "wb") as f:
        f.write(header())
        f.write(body)
    return path


def channels_needed():
    return CHANNELS * FRAMES


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    write(f"{out}/complete.fseq", with_data=True)
    write(f"{out}/truncated.fseq", with_data=False)
    print(f"wrote {out}/complete.fseq and {out}/truncated.fseq")
