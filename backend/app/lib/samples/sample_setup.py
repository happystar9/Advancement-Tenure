"""Uploads the sample files in app/assets/samples to SharePoint when SharePoint does not have them yet."""

import asyncio
import logging
from pathlib import Path

from app.lib.docs.graph_client import require_config, upload_bytes
from app.lib.docs.graph_items import ensure_app_folder, ensure_folders, list_folder_files
from app.lib.samples.shared_samples import SHARED_SAMPLES

SAMPLES_FOLDER = "samples"
ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets" / "samples"

logger = logging.getLogger("app")


def sample_filenames():
    names = {sample["path"].split("/", 1)[1] for sample in SHARED_SAMPLES.values()}

    return sorted(names)


def missing_sample_filenames(existing_names):
    existing = {str(name).lower() for name in existing_names}

    return [name for name in sample_filenames() if name.lower() not in existing]


def upload_missing_samples(assets_dir=ASSETS_DIR):
    ensure_app_folder()
    ensure_folders(SAMPLES_FOLDER)
    missing = missing_sample_filenames(list_folder_files(SAMPLES_FOLDER))

    for name in missing:
        source = assets_dir / name

        if not source.is_file():
            logger.warning("Sample %s is not in SharePoint or in %s", name, assets_dir)
            continue

        upload_bytes(f"{SAMPLES_FOLDER}/{name}", source.read_bytes())
        logger.info("Uploaded sample %s to SharePoint", name)


async def sample_setup_task():
    if not _has_sharepoint_config():
        return

    try:
        await asyncio.to_thread(upload_missing_samples)
    except Exception:
        logger.exception("Could not set up the shared samples in SharePoint")


def _has_sharepoint_config():
    try:
        require_config()
    except RuntimeError:
        logger.info("SharePoint is not configured, skipping the sample setup")

        return False

    return True
