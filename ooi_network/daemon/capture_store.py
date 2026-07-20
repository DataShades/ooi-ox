"""
Capture Image Store — CR LDD-Alpha7-002 (Reconstructed Time, Phase 3)
=====================================================================
Filesystem-backed store for participant-captured images.

This is DELIBERATELY separate from `ingress_store` (the [EXO] ontological anchor),
which records the *physics history only* and must never hold user data. Captured
photos are participant content; they live here, on disk, keyed by experiment +
minute slot, and feed the eventual CKAN dataset export (`ckan_publish.py`).

Layout (under `OOI_CAPTURE_DIR`, default `ooi_network/captures/`):

    captures/
      {experiment_id}/
        0000.jpg            # one image per filled minute slot
        0001.jpg
        dataset.json        # assembled manifest, written on cycle completion

Dependency discipline: standard library only (hashlib + pathlib), so both the
crypto-free dashboard proxy (which writes/serves images) and the SoA (which reads
them for export) can use it without pulling in `cryptography`.
"""

import hashlib
import os
from pathlib import Path
from typing import List, Optional

# captures/ lives under ooi_network/ (one level above daemon/), mirroring logs/.
_DEFAULT_DIR: Path = Path(__file__).parent.parent / "captures"


def base_dir() -> Path:
    """Root capture directory; overridable via OOI_CAPTURE_DIR (read at call time)."""
    override = os.environ.get("OOI_CAPTURE_DIR")
    return Path(override) if override else _DEFAULT_DIR


def _filename(minute_index: int) -> str:
    return f"{int(minute_index):04d}.jpg"


def relpath(experiment_id: str, minute_index: int) -> str:
    """Path of one image relative to base_dir() (forward slashes)."""
    return f"{experiment_id}/{_filename(minute_index)}"


def url(experiment_id: str, minute_index: int) -> str:
    """Public URL the dashboard serves this image at (same-origin → CSP 'self')."""
    return f"/captures/{experiment_id}/{_filename(minute_index)}"


def abspath(experiment_id: str, minute_index: int) -> Path:
    return base_dir() / experiment_id / _filename(minute_index)


def hash_bytes(blob: bytes) -> str:
    """SHA-256 hex of the image bytes — the canonical `image_hash`."""
    return hashlib.sha256(blob).hexdigest()


def save(experiment_id: str, minute_index: int, blob: bytes) -> str:
    """Write the image to disk and return its `image_hash` (SHA-256 hex)."""
    path = abspath(experiment_id, minute_index)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return hash_bytes(blob)


def exists(experiment_id: str, minute_index: int) -> bool:
    return abspath(experiment_id, minute_index).exists()


def remove(experiment_id: str, minute_index: int) -> bool:
    """Delete one image (moderation). Returns True if a file was removed."""
    path = abspath(experiment_id, minute_index)
    try:
        path.unlink()
        return True
    except FileNotFoundError:
        return False


def manifest_path(experiment_id: str) -> Path:
    """Where the assembled dataset manifest is written on cycle completion."""
    return base_dir() / experiment_id / "dataset.json"


def list_images(experiment_id: str) -> List[str]:
    """Sorted relative filenames of stored images for an experiment (excludes manifest)."""
    d = base_dir() / experiment_id
    if not d.is_dir():
        return []
    return sorted(p.name for p in d.glob("*.jpg"))
