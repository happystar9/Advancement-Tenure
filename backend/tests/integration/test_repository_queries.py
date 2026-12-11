"""Runs every read query in app/repositories once against the migrated schema, so a renamed
column, a bad join or a wrong `$n` placeholder fails here instead of in production.

New `find_`/`count_`/`load_`/`is_`/`has_` functions are picked up automatically. If one takes
a parameter name that is not in `argument_values`, the test fails and says which name to add."""

import importlib
import inspect
import pkgutil
from datetime import datetime, timedelta, timezone

import pytest

import app.repositories
from app.db import query
from app.errors import HttpError
from app.repositories.fet_forms.form_pdf_repository import SYNOPSIS_PDF
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from tests.integration.factories import (
    DIVISION,
    create_fet_team,
    email_of,
    make_cast,
    request,
    sign_in_faculty,
)
from tests.integration.integration_db import current_client

pytestmark = pytest.mark.integration

READ_PREFIXES = ("find_", "count_", "load_", "is_", "has_")
# Reads Oracle; integration tests never reach Banner.
SKIPPED_MODULES = {"app.repositories.banner.banner_source"}


def read_functions():
    found = []

    for module_info in pkgutil.walk_packages(app.repositories.__path__, "app.repositories."):
        if module_info.name in SKIPPED_MODULES:
            continue

        module = importlib.import_module(module_info.name)

        for name, function in inspect.getmembers(module, inspect.iscoroutinefunction):
            if function.__module__ == module.__name__ and name.startswith(READ_PREFIXES):
                found.append(pytest.param(function, id=f"{module_info.name.rsplit('.', 1)[1]}.{name}"))

    return found


async def argument_values():
    cast = await make_cast()
    review_id = await create_fet_team(cast)
    dossier_id = (await query("SELECT dossier_id FROM review WHERE id = $1", [review_id])).rows[0]["dossier_id"]
    now = datetime.now(timezone.utc)
    lead = await sign_in_faculty(cast.lead, "fet_lead", activeReviewId=review_id)

    return {
        "req": request(lead),
        "review_id": review_id,
        "review_ids": [review_id],
        "review": (await find_review_form_context(review_id)) or {},
        "review_types": ["tenure"],
        "faculty_id": cast.candidate,
        "ids": [cast.candidate, cast.lead],
        "id": cast.candidate,
        "actor_id": cast.lead,
        "staff_id": cast.admin,
        "dossier_id": dossier_id,
        "current_id": dossier_id,
        "source_dossier_id": dossier_id,
        "parent_id": None,
        "id_hash": "0" * 64,
        "email": await email_of("faculty", cast.candidate),
        "role_name": "fet_member",
        "office_name": "division_dean",
        "name": "fet_lead",
        "type": "tenure",
        "types": ["tenure"],
        "label": "Cover letter",
        "letter_category": "FET recommendation letter",
        "division": DIVISION,
        "status": "open",
        "client": current_client(),
        "field": "rank",
        "target": SYNOPSIS_PDF,
        "row_id": review_id,
        "doc_id": 1,
        "doc_ids": [1],
        "doc_type": "pdf",
        "folder_id": 1,
        "folder": "Jane Doe",
        "category_id": 1,
        "response_id": 1,
        "viewer_kind": "candidate",
        "can_write": True,
        "before": now,
        "today_start": now - timedelta(hours=1),
        "week_start": now - timedelta(days=7),
        "where": "TRUE",
        "params": [],
        "limit": 10,
        "offset": 0,
        "scope": "current",
        "staff_roles": ["admin", "atc"],
    }


def required_arguments(function, values):
    arguments = {}

    for name, parameter in inspect.signature(function).parameters.items():
        if parameter.default is not inspect.Parameter.empty:
            continue

        if name not in values:
            pytest.fail(f"Add a value for parameter `{name}` (used by {function.__name__}) to argument_values")

        arguments[name] = values[name]

    return arguments


@pytest.mark.parametrize("function", read_functions())
def test_read_query_runs_against_the_real_schema(run, function):
    async def scenario():
        arguments = required_arguments(function, await argument_values())

        # An HttpError means the SQL ran and the function reported a missing or invalid row on purpose.
        try:
            await function(**arguments)
        except HttpError:
            pass

    run(scenario)
