import unicodedata
from urllib.parse import quote


def _clean_name(name, fallback):
    return str(name or fallback).replace("\r", "_").replace("\n", "_").replace('"', "_")


def _ascii_char(char):
    ascii_part = unicodedata.normalize("NFKD", char).encode("ascii", "ignore").decode("ascii")

    return ascii_part or "_"


def _ascii_name(name):
    return "".join(_ascii_char(char) for char in name).replace("\\", "_")


def content_disposition_header(name, disposition="inline", fallback="document"):
    """Content-Disposition that stays Latin-1 safe: an ASCII filename plus a UTF-8 filename* when needed."""
    filename = _clean_name(name, fallback)
    header = f'{disposition}; filename="{_ascii_name(filename)}"'

    if filename.isascii():
        return header

    return f"{header}; filename*=UTF-8''{quote(filename, safe='')}"
