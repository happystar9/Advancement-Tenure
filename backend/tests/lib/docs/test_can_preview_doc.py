from app.lib.docs.file_store import can_preview_doc


def test_lets_the_browser_preview_pdf_images_audio_and_common_video():
    allowed = [
        "pdf",
        "PDF",
        "png",
        "jpg",
        "jpeg",
        "gif",
        "webp",
        "svg",
        "mp3",
        "wav",
        "m4a",
        "mp4",
        "webm",
        "txt",
    ]

    for doc_type in allowed:
        assert can_preview_doc(doc_type) is True, doc_type


def test_does_not_preview_messier_or_unsupported_types():
    blocked = [
        "csv",
        "json",
        "xml",
        "md",
        "html",
        "mov",
        "docx",
        "xlsx",
        "pptx",
        "zip",
    ]

    for doc_type in blocked:
        assert can_preview_doc(doc_type) is False, doc_type


def test_returns_false_for_an_unknown_or_empty_type():
    assert can_preview_doc("exe") is False
    assert can_preview_doc("") is False
    assert can_preview_doc(None) is False
