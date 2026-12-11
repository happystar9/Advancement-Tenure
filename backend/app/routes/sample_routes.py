from fastapi import APIRouter, Request

from app.handlers.samples.get_dossier_sample import handle_get_dossier_sample
from app.request_view import RequestView
from app.routes.common import query_as_strings, sharepoint_redirect

router = APIRouter()


@router.get("/{sampleId}/sharepoint")
async def open_dossier_sample(sampleId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"sampleId": sampleId},
    )
    result = await handle_get_dossier_sample(req)

    return sharepoint_redirect(result, "Sample not found")
