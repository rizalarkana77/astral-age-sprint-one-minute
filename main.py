#!/usr/bin/env python3
"""Hand in the keyframe sheet of the Astral Age pilot video.

The video itself (video.mp4) was rendered beforehand by make_video.py;
the sandbox program only copies its sheet to the output directory.
"""

import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(out_dir, "entry.png")
    source = os.path.join(here, "keyframes.jpg")
    shutil.copyfile(source, out)
    # The gate caps the sheet at 1 MiB; fail loudly rather than hand
    # in an image the gate would refuse.
    size = os.path.getsize(out)
    if size > 1048576:
        raise SystemExit(f"keyframes sheet too large: {size} bytes")
    print(out)


if __name__ == "__main__":
    main()
