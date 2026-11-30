"""Render Word pages at a resolution suitable for the review window."""

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Tuple


def render_word_pages(docx: bytes) -> Tuple[bytes, ...]:
    """Use Writer to lay out the same Word file that the user can download."""
    converter = shutil.which("soffice") or shutil.which("libreoffice")
    mac_app = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    if not converter and mac_app.is_file():
        converter = str(mac_app)
    if not converter:
        raise RuntimeError("Install LibreOffice to display Word pages on this server.")
    rasterizer = shutil.which("pdftoppm")
    if not rasterizer:
        raise RuntimeError("Install Poppler to display Word pages on this server.")

    with TemporaryDirectory(prefix="resumefit-preview-") as directory:
        workspace = Path(directory)
        source = workspace / "resume.docx"
        source.write_bytes(docx)
        options = {
            "check": True,
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "timeout": 35,
        }

        # Each conversion has its own profile, so concurrent sessions stay independent.
        try:
            subprocess.run(
                [
                    converter,
                    f"-env:UserInstallation={(workspace / 'profile').as_uri()}",
                    "--headless",
                    "--norestore",
                    "--convert-to",
                    "pdf:writer_pdf_Export",
                    "--outdir",
                    str(workspace),
                    str(source),
                ],
                **options,
            )
            subprocess.run(
                [rasterizer, "-png", "-scale-to", "1650", str(source.with_suffix(".pdf")), str(workspace / "page")],
                **options,
            )
            files = sorted(workspace.glob("page-*.png"), key=lambda path: int(path.stem.rsplit("-", 1)[-1]))
            images = tuple(path.read_bytes() for path in files)
            if not images:
                raise OSError("Page conversion produced no images.")
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError("Couldn't render the Word pages. Try refreshing the preview.") from exc

    return images
