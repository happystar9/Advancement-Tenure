import asyncio

from app.errors import HttpError, ValidationError


def run_handler(coroutine):
    """Runs a handler the way the app does: a raised HttpError or ValidationError becomes its error response."""
    try:
        return asyncio.run(coroutine)
    except HttpError as error:
        return {"status": error.status_code, "json": {"error": str(error)}}
    except ValidationError as error:
        return {"status": 400, "json": {"error": str(error)}}
