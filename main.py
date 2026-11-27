import base64
import os
import sys


def main():
    repository = os.path.dirname(os.path.realpath(__file__))
    encoded_path = os.path.join(repository, "entry.png.b64")
    try:
        with open(encoded_path, "rb") as encoded_file:
            png_bytes = base64.b64decode(encoded_file.read().strip(), validate=True)
        if png_bytes[:8] != bytes.fromhex("89504e470d0a1a0a"):
            raise ValueError("the bundled image is not a PNG")
        destination = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(destination, exist_ok=True)
        with open(os.path.join(destination, "entry.png"), "wb") as output_file:
            output_file.write(png_bytes)
    except (OSError, ValueError) as error:
        sys.stderr.write(f"entry image failed: {error}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
