FILE_CONTENT_SECURITY_POLICY = "sandbox; default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'"

FILE_SECURITY_HEADERS = {
    "Content-Security-Policy": FILE_CONTENT_SECURITY_POLICY,
    "X-Content-Type-Options": "nosniff",
}


def file_response_headers(headers=None):
    """Headers for any response that returns file bytes, so an opened file (such as an SVG) cannot run script."""
    return {**(headers or {}), **FILE_SECURITY_HEADERS}
