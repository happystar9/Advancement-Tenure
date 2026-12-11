import asyncio
from unittest.mock import AsyncMock

from app.repositories.fet_forms import review_doc_repository as review_docs


def test_attach_and_replace_write_the_doc_rows():
    client = AsyncMock()

    asyncio.run(review_docs.attach_review_doc(client, 7, 11, 3))
    asyncio.run(review_docs.replace_review_doc_file(client, 11, "Letter", "a/b.pdf", 3))
    attach, replace = client.query.await_args_list

    assert "INSERT INTO doc_review" in attach.args[0]
    assert attach.args[1] == [11, 7, 3]
    assert "UPDATE doc" in replace.args[0]
    assert replace.args[1] == ["Letter", "a/b.pdf", 3, 11]


def stub_removal(monkeypatch, released):
    calls = []
    client = AsyncMock()

    async def transaction(work):
        return await work(client)

    async def remove_docs(_client, doc_ids):
        calls.append(("remove_docs", doc_ids))

    async def released_paths(_client, paths):
        calls.append(("released_paths", paths))
        return released

    monkeypatch.setattr(review_docs, "with_transaction", transaction)
    monkeypatch.setattr(review_docs, "remove_docs", remove_docs)
    monkeypatch.setattr(review_docs, "released_paths", released_paths)

    return client, calls


def test_remove_detaches_deletes_runs_extra_steps_then_releases_paths(monkeypatch):
    client, calls = stub_removal(monkeypatch, ["a/b.pdf"])

    async def extra(_client):
        calls.append(("extra", None))

    unused = asyncio.run(review_docs.remove_review_doc(7, 11, "a/b.pdf", extra))

    assert unused == ["a/b.pdf"]
    assert client.query.await_args.args == ("DELETE FROM doc_review WHERE doc_id = $1 AND review_id = $2", [11, 7])
    assert calls == [("remove_docs", [11]), ("extra", None), ("released_paths", ["a/b.pdf"])]


def test_remove_returns_an_empty_list_when_nothing_is_released(monkeypatch):
    stub_removal(monkeypatch, None)

    assert asyncio.run(review_docs.remove_review_doc(7, 11, "a/b.pdf")) == []
