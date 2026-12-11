import asyncio

import pytest

from app.lib.fet_forms import form_pdf
from app.lib.fet_forms.form_pdf_html import html_digest

HTML = "<html><body>Form</body></html>"
FOLDER = "Jane Doe/Reviews/FET Tenure 2026/Course observations"


class PdfStore:
    def __init__(self, path=None, digest=None, claim_succeeds=True):
        self.path = path
        self.digest = digest
        self.claim_succeeds = claim_succeeds
        self.calls = []

    async def find_pdf_state(self, target, row_id):
        return {"path": self.path, "hash": self.digest}

    async def claim_pdf_path(self, target, row_id, path, digest):
        self.calls.append(("claim", path))

        if not self.claim_succeeds:
            self.path = "Jane Doe/Reviews/first.pdf"
            return False

        self.path, self.digest = path, digest
        return True

    async def save_pdf_hash(self, target, row_id, path, digest):
        self.calls.append(("hash", digest))
        self.digest = digest

    async def clear_pdf_state(self, target, row_id, path):
        self.calls.append(("clear", path))
        self.path, self.digest = None, None
        return True

    async def html_to_pdf(self, html):
        self.calls.append(("convert", html))
        return b"%PDF-1.7"

    async def save_file(self, buffer, name, folder):
        self.calls.append(("save", f"{folder}/{name}"))
        return f"{folder}/{name}"

    async def replace_file(self, path, buffer):
        self.calls.append(("replace", path))

    async def delete_file(self, path):
        self.calls.append(("delete", path))


@pytest.fixture
def store_for(monkeypatch):
    def install(store):
        for name in (
            "find_pdf_state",
            "claim_pdf_path",
            "save_pdf_hash",
            "clear_pdf_state",
            "html_to_pdf",
            "save_file",
            "replace_file",
            "delete_file",
        ):
            monkeypatch.setattr(form_pdf, name, getattr(store, name))

        return store

    return install


def publish(store_for, store):
    store_for(store)
    asyncio.run(form_pdf.publish_form_pdf("observation", 4, HTML, FOLDER, "Form C1.pdf"))

    return [call[0] for call in store.calls]


def test_first_submit_saves_a_new_pdf_to_the_form_folder(store_for):
    store = PdfStore()

    assert publish(store_for, store) == ["convert", "save", "claim"]
    assert store.path == f"{FOLDER}/Form C1.pdf"
    assert store.digest == html_digest(HTML)


def test_unchanged_form_keeps_its_existing_pdf(store_for):
    store = PdfStore(path=f"{FOLDER}/Form C1.pdf", digest=html_digest(HTML))

    assert publish(store_for, store) == []


def test_changed_form_replaces_the_old_pdf_at_the_same_path(store_for):
    store = PdfStore(path=f"{FOLDER}/Form C1.pdf", digest="old")

    assert publish(store_for, store) == ["convert", "hash", "replace", "hash"]
    assert ("replace", f"{FOLDER}/Form C1.pdf") in store.calls
    assert store.calls[1] == ("hash", None)
    assert store.digest == html_digest(HTML)


def test_losing_a_race_drops_the_extra_copy_and_replaces_the_first(store_for):
    store = PdfStore(claim_succeeds=False)

    assert publish(store_for, store) == ["convert", "save", "claim", "delete", "hash", "replace", "hash"]
    assert ("delete", f"{FOLDER}/Form C1.pdf") in store.calls
    assert ("replace", "Jane Doe/Reviews/first.pdf") in store.calls


def test_remove_form_pdf_clears_the_row_and_deletes_the_file(store_for):
    store = store_for(PdfStore(path=f"{FOLDER}/Form D.pdf", digest="abc"))

    asyncio.run(form_pdf.remove_form_pdf("comprehensive", 2))

    assert store.calls == [("clear", f"{FOLDER}/Form D.pdf"), ("delete", f"{FOLDER}/Form D.pdf")]


def test_refresh_quietly_logs_instead_of_failing_the_request(caplog):
    async def failing_refresh(row_id):
        raise OSError("Could not reach SharePoint")

    asyncio.run(form_pdf.refresh_quietly(failing_refresh, 4))

    assert "Could not save a form PDF to SharePoint" in caplog.text
