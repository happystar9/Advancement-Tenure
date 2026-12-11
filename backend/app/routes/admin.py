from fastapi import APIRouter, Request

from app.handlers.admin.access_handlers import (
    handle_get_access,
    handle_get_access_candidates,
    handle_get_access_places,
    handle_post_access_grant,
    handle_post_access_match_banner,
    handle_post_access_revoke,
)
from app.handlers.admin.audit_log_handlers import (
    handle_get_audit_log_summary,
    handle_get_audit_logs,
)
from app.handlers.admin.banner_conflicts_handlers import (
    handle_get_banner_conflict_summary,
    handle_get_banner_conflicts,
    handle_post_banner_conflicts_resolve,
)
from app.handlers.admin.get_storage_audit import handle_get_storage_audit
from app.handlers.admin.missing_rank_handlers import (
    handle_get_missing_rank,
    handle_post_missing_rank,
)
from app.handlers.admin.post_banner_sync import handle_post_banner_sync
from app.handlers.admin.post_faculty_track import handle_post_faculty_track
from app.handlers.email.email_settings_handlers import handle_get_email_settings, handle_put_email_settings
from app.handlers.admin.review_access_handlers import (
    handle_get_review_access,
    handle_post_review_access,
    handle_post_review_access_retry,
    handle_post_review_access_revoke,
    handle_post_review_access_revoke_bulk,
)
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings, read_json_body

router = APIRouter()


@router.get("/audit-logs")
async def get_audit_logs(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_audit_logs, req)


@router.get("/audit-logs/summary")
async def get_audit_log_summary(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_audit_log_summary, req)


@router.get("/review-access")
async def get_review_access(request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_get_review_access, req)


@router.post("/review-access/{reviewId}/grant")
async def grant_review_access(reviewId: str, request: Request):
    req = RequestView(
        body=await read_json_body(request),
        params={"reviewId": reviewId},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_review_access, req)


@router.post("/review-access/{reviewId}/revoke")
async def revoke_review_access(reviewId: str, request: Request):
    req = RequestView(
        body=await read_json_body(request),
        params={"reviewId": reviewId},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_review_access_revoke, req)


@router.post("/review-access/revoke")
async def revoke_review_access_bulk(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_review_access_revoke_bulk, req)


@router.post("/review-access/{reviewId}/retry")
async def retry_review_access(reviewId: str, request: Request):
    req = RequestView(
        params={"reviewId": reviewId},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_review_access_retry, req)


@router.post("/banner-sync")
async def post_banner_sync(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_post_banner_sync, req)


@router.get("/email-settings")
async def get_email_settings(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_email_settings, req)


@router.put("/email-settings")
async def put_email_settings(request: Request):
    req = RequestView(params={}, body=await read_json_body(request), identity=getattr(request.state, "identity", None))

    return await call_handler(handle_put_email_settings, req)


@router.get("/banner-conflicts")
async def get_banner_conflicts(request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_get_banner_conflicts, req)


@router.get("/banner-conflicts/summary")
async def get_banner_conflict_summary(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_banner_conflict_summary, req)


@router.get("/banner-conflicts/missing-rank")
async def get_missing_rank(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_missing_rank, req)


@router.post("/banner-conflicts/missing-rank")
async def set_missing_rank(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_missing_rank, req)


@router.post("/banner-conflicts/track")
async def set_faculty_track(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_faculty_track, req)


@router.post("/banner-conflicts/resolve")
async def resolve_banner_conflicts(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_banner_conflicts_resolve, req)


@router.get("/access")
async def get_access(request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={},
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_get_access, req)


@router.get("/access/candidates")
async def get_access_candidates(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_access_candidates, req)


@router.get("/access/places")
async def get_access_places(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_access_places, req)


@router.post("/access/grant")
async def grant_access(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_access_grant, req)


@router.post("/access/revoke")
async def revoke_access(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_access_revoke, req)


@router.post("/access/match-banner")
async def match_access_to_banner(request: Request):
    req = RequestView(
        body=await read_json_body(request),
        identity=getattr(request.state, "identity", None),
    )

    return await call_handler(handle_post_access_match_banner, req)


@router.get("/storage-audit")
async def get_storage_audit(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_storage_audit, req)
