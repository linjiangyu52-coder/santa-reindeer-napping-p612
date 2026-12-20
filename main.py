"""Snooze Button on the Rooftop.

Writes the entry picture: Santa's reindeer fast asleep on a snowy
rooftop on Christmas Eve, sleep mask on, head on a gift-box pillow,
one hoof snoozing a ringing alarm clock, its red harness only half
buckled with the loose strap trailing in the snow, while Santa
stands hands-on-hips beside the loaded, waiting sleigh.

The picture ships beside this program as picture.png. Running the
program validates it against the competition gate (a whole PNG,
1024x1024, at most 1 MiB) and copies it to /output/entry.png.
Only the Python standard library is used.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "picture.png"
DESTINATION = Path("/output/entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # the gate's 1 MiB cap


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG's IHDR chunk."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("picture.png does not start with a PNG signature")
    if data[12:16] != b"IHDR":
        raise ValueError("picture.png has no IHDR chunk after its signature")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(data: bytes) -> None:
    """Fail loudly if the shipped picture would miss the gate."""
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"picture.png is {len(data)} bytes, over the {MAX_BYTES}-byte cap"
        )
    width, height = png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"picture.png is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )


def write_entry(destination: Path = DESTINATION) -> Path:
    data = SOURCE.read_bytes()
    check_gate(data)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, destination)
    return destination


def main(argv: list[str]) -> int:
    destination = Path(argv[1]) if len(argv) > 1 else DESTINATION
    written = write_entry(destination)
    print(f"wrote {written} ({written.stat().st_size} bytes, "
          f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
