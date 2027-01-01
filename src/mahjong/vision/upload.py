"""Small, dependency-free helpers for the local image upload endpoint."""

from email import policy
from email.parser import BytesParser
from pathlib import Path

MAX_IMAGE_BYTES = 15 * 1024 * 1024


def extract_image_upload(content_type: str, body: bytes) -> tuple[bytes, str]:
    """Extract one image from a multipart request.

    The UI sends a single field named ``image``.  This helper deliberately
    accepts only image MIME types and returns bytes plus a safe suffix for a
    temporary file; it never trusts a client-provided path.
    """

    if len(body) > MAX_IMAGE_BYTES:
        raise ValueError("image is larger than 15 MiB")
    if not content_type.lower().startswith("multipart/form-data"):
        raise ValueError("expected multipart/form-data image upload")

    raw_headers = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode()
    )
    message = BytesParser(policy=policy.default).parsebytes(raw_headers + body)
    for part in message.walk():
        if part.is_multipart():
            continue
        disposition = part.get("Content-Disposition", "")
        if "name=\"image\"" not in disposition and "name=image" not in disposition:
            continue
        mime_type = part.get_content_type().lower()
        if not mime_type.startswith("image/"):
            raise ValueError("uploaded file must be an image")
        content = part.get_payload(decode=True) or b""
        if not content:
            raise ValueError("uploaded image is empty")
        filename = part.get_filename() or "upload.jpg"
        suffix = Path(filename).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
            suffix = ".jpg"
        return content, suffix
    raise ValueError("missing image field")
