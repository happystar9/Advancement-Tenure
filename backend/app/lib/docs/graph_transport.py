import socket
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, build_opener

REQUEST_TIMEOUT_SECONDS = 120
# A failed name lookup sends nothing, so retrying it is safe even for writes.
DNS_TRIES = 3
DNS_RETRY_SECONDS = 0.5


class RefuseRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, msg, headers, fp)


def send_request(request, follow_redirect):
    for attempt in range(1, DNS_TRIES + 1):
        try:
            return _open(request, follow_redirect)
        except URLError as error:
            if not is_dns_failure(error) or attempt == DNS_TRIES:
                raise OSError("Could not reach SharePoint") from error

        time.sleep(DNS_RETRY_SECONDS * attempt)

    raise OSError("Could not reach SharePoint")


def is_dns_failure(error):
    return isinstance(getattr(error, "reason", None), socket.gaierror)


def _open(request, follow_redirect):
    opener = build_opener() if follow_redirect else build_opener(RefuseRedirects)

    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return response.status, response.headers, response.read()
    except HTTPError as error:
        return error.code, error.headers, error.read()
