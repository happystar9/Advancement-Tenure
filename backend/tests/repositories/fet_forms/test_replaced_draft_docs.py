import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.repositories.fet_forms import comprehensive_review_repository as comprehensive
from app.repositories.fet_forms import course_observation_repository as observations

OLD_PATH = "Observations/old.pdf"
NEW_PATH = "Observations/new.pdf"


def rows(items):
    return SimpleNamespace(rows=items)


class DraftStore:
    """A fake transaction client holding one draft that points at doc 9."""

    def __init__(self, status="draft"):
        self.row = {"id": 4, "doc_id": 9, "status": status, "kind": "additional"}
        self.doc_paths = {9: OLD_PATH, 11: NEW_PATH}

    async def transaction(self, work):
        return await work(self)

    async def query(self, sql, params):
        sql = " ".join(sql.split())

        if sql.startswith("SELECT doc_id FROM"):
            return rows([{"doc_id": self.row["doc_id"]}])

        if sql.startswith("INSERT INTO comprehensive_review"):
            return rows([{"id": 5, "doc_id": params[5]}])

        if sql.startswith(("UPDATE course_observation", "UPDATE comprehensive_review")):
            self.row["doc_id"] = params[2]

            return rows([dict(self.row)])

        if sql.startswith("DELETE FROM course_observation"):
            return rows([{"id": self.row["id"]}] if self.row["status"] == "draft" else [])

        if sql.startswith("SELECT file_path FROM doc WHERE id"):
            path = self.doc_paths.get(params[0])

            return rows([{"file_path": path}] if path else [])

        if sql.startswith("DELETE FROM doc WHERE"):
            for doc_id in params[0]:
                self.doc_paths.pop(doc_id, None)

        if sql.startswith("SELECT file_path FROM doc WHERE file_path"):
            return rows([{"file_path": path} for path in self.doc_paths.values() if path in params[0]])

        return rows([])


def use_store(monkeypatch, module, store):
    monkeypatch.setattr(module, "with_transaction", store.transaction)

    if module is observations:
        monkeypatch.setattr(observations, "find_by_id", AsyncMock(return_value={"id": 4}))


def save_observation(doc_id, source="file"):
    return observations.update_draft(
        id=4,
        source=source,
        payload=None,
        doc_id=doc_id,
        course_observed=None,
        observed_on=None,
        actor_id=6,
    )


def test_reuploading_an_observation_file_deletes_the_old_doc(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, observations, store)

    saved = asyncio.run(save_observation(11))

    assert saved == {"row": {"id": 4}, "unusedPaths": [OLD_PATH]}
    assert store.doc_paths == {11: NEW_PATH}


def test_switching_an_observation_to_the_form_deletes_its_file(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, observations, store)

    saved = asyncio.run(save_observation(None, source="form"))

    assert saved["unusedPaths"] == [OLD_PATH]
    assert 9 not in store.doc_paths


def test_saving_an_observation_with_the_same_doc_keeps_it(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, observations, store)

    saved = asyncio.run(save_observation(9))

    assert saved["unusedPaths"] == []
    assert store.doc_paths[9] == OLD_PATH


def test_a_file_another_doc_still_uses_is_not_released(monkeypatch):
    store = DraftStore()
    store.doc_paths[12] = OLD_PATH
    use_store(monkeypatch, observations, store)

    saved = asyncio.run(save_observation(11))

    assert saved["unusedPaths"] == []
    assert 9 not in store.doc_paths


def test_deleting_an_observation_draft_deletes_its_doc(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, observations, store)

    removed = asyncio.run(observations.delete_draft(4))

    assert removed == {"unusedPaths": [OLD_PATH]}
    assert 9 not in store.doc_paths


def test_a_submitted_observation_keeps_its_doc_when_delete_is_refused(monkeypatch):
    store = DraftStore(status="submitted")
    use_store(monkeypatch, observations, store)

    removed = asyncio.run(observations.delete_draft(4))

    assert removed == {"unusedPaths": []}
    assert store.doc_paths[9] == OLD_PATH


def save_comprehensive(existing, doc_id, source="file"):
    return comprehensive.save_draft(
        review_id=7,
        source=source,
        payload=None,
        doc_id=doc_id,
        actor_id=6,
        existing=existing,
        kind="additional",
        owner_faculty_id=6,
    )


def test_reuploading_a_comprehensive_review_file_deletes_the_old_doc(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, comprehensive, store)

    saved = asyncio.run(save_comprehensive({"id": 4}, 11))

    assert saved["row"]["doc_id"] == 11
    assert saved["unusedPaths"] == [OLD_PATH]
    assert store.doc_paths == {11: NEW_PATH}


def test_switching_a_comprehensive_review_to_the_form_deletes_its_file(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, comprehensive, store)

    saved = asyncio.run(save_comprehensive({"id": 4}, None, source="form"))

    assert saved["unusedPaths"] == [OLD_PATH]
    assert 9 not in store.doc_paths


def test_starting_a_comprehensive_review_deletes_nothing(monkeypatch):
    store = DraftStore()
    use_store(monkeypatch, comprehensive, store)

    saved = asyncio.run(save_comprehensive(None, 11))

    assert saved == {"row": {"id": 5, "doc_id": 11}, "unusedPaths": []}
    assert store.doc_paths == {9: OLD_PATH, 11: NEW_PATH}
