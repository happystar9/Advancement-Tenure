from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.docs.review_access_window import acting_needs_window
from app.lib.fet_forms.viewer_filter import (
    is_doc_visible_to_viewer,
    is_synopsis_file_visible,
    review_viewer,
    visible_docs,
)
from app.repositories import review_folder_grants as grants
from app.repositories.dossiers.doc_review_links import find_doc_review_links

DOC_NOT_RELEASED = "This document is not available to you yet"
DOC_OTHER_REVIEW = "This document belongs to a review you are not on"


async def fet_open_review_ids(acting):
    """The reviews a FET reader has an open window on, or None when the reader is not acting as FET."""
    if not acting_needs_window(acting.get("role_name"), acting.get("is_admin")):
        return None

    return await grants.open_review_ids(acting.get("faculty_id"), acting.get("role_name"))


def is_on_open_reviews(doc_links, open_ids):
    """A doc tied to no review is the candidate's own material; review docs need every review to be open."""
    if open_ids is None:
        return True

    return all(link.get("review_id") in open_ids for link in doc_links)


async def docs_for_viewer(req, candidate_id, docs):
    """The candidate's dossier list, minus review documents this reader may not see yet. Admins get every doc."""
    acting = acting_from_request(req)
    viewer = review_viewer(acting, candidate_id)

    if viewer is None and acting.get("is_admin"):
        return docs

    links = await find_doc_review_links([doc.get("id") for doc in docs])

    if viewer is None:
        open_ids = await fet_open_review_ids(acting)

        return [
            doc
            for doc in docs
            if is_synopsis_file_visible(links.get(doc.get("id"), []), acting, candidate_id)
            and is_on_open_reviews(links.get(doc.get("id"), []), open_ids)
        ]

    return visible_docs(docs, links, viewer)


async def visible_doc_id(req, candidate_id, doc_id):
    if doc_id is None:
        return None

    visible = await docs_for_viewer(req, candidate_id, [{"id": doc_id}])

    return doc_id if visible else None


async def require_doc_visible_to_viewer(req, doc_id, candidate_id):
    acting = acting_from_request(req)
    viewer = review_viewer(acting, candidate_id)

    if viewer is None and acting.get("is_admin"):
        return

    links = await find_doc_review_links([doc_id])
    doc_links = links.get(int(doc_id), [])

    if viewer is None:
        if not is_synopsis_file_visible(doc_links, acting, candidate_id):
            raise HttpError(403, DOC_NOT_RELEASED)

        if not is_on_open_reviews(doc_links, await fet_open_review_ids(acting)):
            raise HttpError(403, DOC_OTHER_REVIEW)

        return

    if not is_doc_visible_to_viewer(doc_links, viewer):
        raise HttpError(403, DOC_NOT_RELEASED)
