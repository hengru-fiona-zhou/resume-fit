"""Render a DOCX draft to paginated PDF on the app server."""

import shutil
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Tuple

from pypdf import PdfReader
from pypdf.errors import PdfReadError


def render_word_pages(docx: bytes) -> Tuple[bytes, int]:
    """Use Writer to lay out the same Word file that the user can download."""
    converter = shutil.which("soffice") or shutil.which("libreoffice")
    mac_app = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    if not converter and mac_app.is_file():
        converter = str(mac_app)
    if not converter:
        raise RuntimeError("Install LibreOffice to display Word pages on this server.")

    with TemporaryDirectory(prefix="resumefit-preview-") as directory:
        workspace = Path(directory)
        source = workspace / "resume.docx"
        source.write_bytes(docx)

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
                check=True,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=35,
            )
            pdf = source.with_suffix(".pdf").read_bytes()
            page_count = len(PdfReader(BytesIO(pdf)).pages)
        except (OSError, subprocess.SubprocessError, PdfReadError) as exc:
            raise RuntimeError("Couldn't render the Word pages. Try refreshing the preview.") from exc

    return pdf, page_count
