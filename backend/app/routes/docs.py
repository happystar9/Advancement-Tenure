from fastapi import APIRouter, Request

from app.handlers.docs.document_handlers import (
    handle_download_doc,
    handle_get_doc,
    handle_open_sharepoint_doc,
)
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings, sharepoint_redirect

router = APIRouter()


def _doc_request(doc_id, request):
    return RequestView(
        query=query_as_strings(request),
        params={"docId": doc_id},
    )


@router.get("/{docId}/download")
async def download_doc(docId: str, request: Request):
    return await call_handler(handle_download_doc, _doc_request(docId, request))


@router.get("/{docId}/sharepoint")
async def open_sharepoint_doc(docId: str, request: Request):
    result = await handle_open_sharepoint_doc(_doc_request(docId, request))

    return sharepoint_redirect(result, "Document not found")


@router.get("/{docId}")
async def get_doc(docId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"docId": docId},
    )

    return await call_handler(handle_get_doc, req)
