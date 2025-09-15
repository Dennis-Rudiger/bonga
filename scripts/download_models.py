import hashlib
import os
import pathlib
import sys
import urllib.request


VOICE_KEY = os.environ.get("BONGA_PIPER_VOICE_KEY", "sw_CD-lanfrica-medium")
VOICE_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/sw/sw_CD/lanfrica/medium"

FILES = {
    "onnx": f"{VOICE_KEY}.onnx",
    "json": f"{VOICE_KEY}.onnx.json",
}


def _download(url: str, dest: pathlib.Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url} -> {dest}")
    with urllib.request.urlopen(url) as r, open(dest, "wb") as f:
        f.write(r.read())


def main():
    root = pathlib.Path(__file__).resolve().parents[1]
    out_dir = root / "models" / "piper"
    out_dir.mkdir(parents=True, exist_ok=True)

    for kind, name in FILES.items():
        url = f"{VOICE_BASE_URL}/{name}?download=true"
        dest = out_dir / name
        if dest.exists() and dest.stat().st_size > 0:
            print(f"Exists: {dest}")
            continue
        try:
            _download(url, dest)
        except Exception as e:
            print(f"ERROR downloading {name}: {e}")
            sys.exit(1)

    print("Done. Piper voice ready at:", out_dir)
    print("Tip: set BONGA_PIPER_VOICE_KEY in .env if you change voices.")


if __name__ == "__main__":
    main()
