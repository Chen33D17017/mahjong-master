import pytest

from mahjong.vision.upload import extract_image_upload


def multipart_image(content: bytes = b"fake-jpeg") -> tuple[str, bytes]:
    boundary = "test-boundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="image"; filename="sample.JPG"\r\n'
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode() + content + f"\r\n--{boundary}--\r\n".encode()
    return f'multipart/form-data; boundary="{boundary}"', body


def test_extract_image_upload_returns_bytes_and_safe_suffix() -> None:
    content_type, body = multipart_image(b"image-bytes")

    assert extract_image_upload(content_type, body) == (b"image-bytes", ".jpg")


def test_extract_image_upload_rejects_non_image() -> None:
    content_type, body = multipart_image(b"not-an-image")
    body = body.replace(b"Content-Type: image/jpeg", b"Content-Type: text/plain")

    with pytest.raises(ValueError, match="must be an image"):
        extract_image_upload(content_type, body)


def test_extract_image_upload_rejects_non_multipart() -> None:
    with pytest.raises(ValueError, match="multipart/form-data"):
        extract_image_upload("image/jpeg", b"image")
