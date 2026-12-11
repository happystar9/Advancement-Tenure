from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_acting_admin
from app.lib.auth.identity import identity_from_request
from app.lib.email.email_settings import SETTING_DEFAULTS, SETTING_INFO, normalize_settings, settings_for_page
from app.lib.email.send_email import is_sending_enabled, smtp_config
from app.repositories.email.email_preference_repository import (
    DELIVERIES,
    find_delivery,
    find_setting_overrides,
    save_delivery,
    save_setting,
)

DELIVERY_WORDS = {"immediate": "right away", "summary": "in the daily summary"}


def _own_email(req):
    """The signed-in person's address. Preferences always belong to whoever is signed in."""
    email = str((identity_from_request(req) or {}).get("email") or "").strip().lower()

    if not email:
        raise HttpError(403, "Your account has no email address")

    return email


async def handle_get_my_email_preference(req):
    email = _own_email(req)

    return {"status": 200, "json": {"email": email, "delivery": await find_delivery(email)}}


async def handle_put_my_email_preference(req):
    email = _own_email(req)
    body = req.body if isinstance(req.body, dict) else {}
    delivery = body.get("delivery")

    if delivery not in DELIVERIES:
        raise HttpError(400, "Choose right away or the daily summary")

    await save_delivery(email, delivery)
    await record_audit(req, {
        "action": "edit",
        "tableName": "email_preference",
        "summary": lambda actor: action_summary(actor, f"chose to get notification emails {DELIVERY_WORDS[delivery]}"),
    })

    return {"status": 200, "json": {"email": email, "delivery": delivery}}


async def _settings_payload():
    return {
        "settings": settings_for_page(await find_setting_overrides()),
        "isSendingEnabled": is_sending_enabled() and smtp_config() is not None,
    }


async def handle_get_email_settings(req):
    require_acting_admin(req)

    return {"status": 200, "json": await _settings_payload()}


async def handle_put_email_settings(req):
    require_acting_admin(req)
    body = req.body if isinstance(req.body, dict) else {}

    values = normalize_settings(body.get("settings") if isinstance(body.get("settings"), dict) else {})

    current = await find_setting_overrides()
    changed = {key: value for key, value in values.items() if value != current.get(key, SETTING_DEFAULTS[key])}
    staff_id = (identity_from_request(req) or {}).get("staffId")

    for key, value in changed.items():
        await save_setting(key, value, staff_id)

    if changed:
        labels = ", ".join(SETTING_INFO[key][1] for key in changed)
        await record_audit(req, {
            "action": "edit",
            "tableName": "email_setting",
            "summary": lambda actor: action_summary(actor, "changed email settings:", labels),
            "details": changed,
        })

    return {"status": 200, "json": await _settings_payload()}
