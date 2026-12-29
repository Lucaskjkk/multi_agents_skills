#!/usr/bin/env python3
"""Build dist/ai-engineering-team.zip, a ready-to-install download."""
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from install import BUNDLE, NAME, ROOT  # noqa: E402

OUTPUT = ROOT / "dist" / f"{NAME}.zip"
CONTENTS = [*BUNDLE, "README.md", "docs", "examples"]


def contents():
    """Map archive paths to bytes. Extracting yields a folder named after the skill."""
    out = {}
    for item in CONTENTS:
        src = ROOT / item
        for f in sorted(src.rglob("*")) if src.is_dir() else [src]:
            if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
                out[f"{NAME}/{f.relative_to(ROOT).as_posix()}"] = f.read_bytes()
    return out


def build(output=OUTPUT):
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as z:
        for name, data in contents().items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return output


if __name__ == "__main__":
    print(f"wrote {build().relative_to(ROOT)}")
