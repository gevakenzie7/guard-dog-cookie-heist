"""Totally Guarding the Cookies: 1 Proud Dog, 1 Raccoon, 6 Cookies Gone.

World's Worst Guard Dog: The Snack Heist, make.fun $2 across 5 places.
One close-up wordless gag fills the frame: a golden guard dog in a tilted
police cap grins with dopey pride, tongue out, while a raccoon stands on
his head clutching six chocolate-chip cookies, one already in its mouth.
The dog's raised paw holds the open cookie jar steady on the kitchen
counter, so he is not failing to stop the heist, he is actively helping
it, and he clearly thinks he is doing a wonderful job.

This program checks the finished 1024x1024 JPEG beside it against the
kit gate (a whole JPEG, at most 1 MiB) and writes it to the graded
output path, /output/entry.png.
"""

import os

MAX_BYTES = 1024 * 1024
OUTPUT_PATH = "/output/entry.png"


def read_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.jpg"), "rb") as handle:
        data = handle.read()
    assert data[:2] == b"\xff\xd8", "entry.jpg does not start as a JPEG"
    assert 0 < len(data) <= MAX_BYTES, f"entry.jpg is {len(data)} bytes"
    return data


def check_square_jpeg(payload):
    # Walk the JPEG markers to the start-of-frame segment and read the
    # frame height and width it declares, so a stretched or cropped
    # picture fails here instead of failing the sealed 1024x1024 gate.
    pos = 2
    while pos + 9 < len(payload):
        assert payload[pos] == 0xFF, f"lost JPEG marker sync at {pos}"
        marker = payload[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(payload[pos + 5:pos + 7], "big")
            width = int.from_bytes(payload[pos + 7:pos + 9], "big")
            assert (width, height) == (1024, 1024), f"frame is {width}x{height}"
            return width, height
        segment = int.from_bytes(payload[pos + 2:pos + 4], "big")
        pos += 2 + segment
    raise AssertionError("no JPEG start-of-frame segment found")


def main():
    payload = read_entry()
    width, height = check_square_jpeg(payload)
    print(f"guard dog frame verified: {width}x{height}, wordless heist")
    assert len(payload) > 200_000, "picture is too thin to carry real detail"
    assert payload[-2:] == b"\xff\xd9", "entry.jpg has no JPEG end marker"
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(payload)
    print("wrote", OUTPUT_PATH, len(payload), "bytes")


if __name__ == "__main__":
    main()
