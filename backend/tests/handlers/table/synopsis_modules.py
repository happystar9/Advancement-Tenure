from app.handlers.table import synopsis_handlers
from app.lib.fet_forms import review_synopsis

# The A&T letter handlers and the helpers they share; a fake goes into every module that imports the name.
SYNOPSIS_MODULES = (review_synopsis, synopsis_handlers)
ACTING_MODULES = tuple(module for module in SYNOPSIS_MODULES if hasattr(module, "acting_from_request"))


def patch_synopsis(monkeypatch, name, value):
    modules = [module for module in SYNOPSIS_MODULES if hasattr(module, name)]

    assert modules, f"No A&T letter module imports {name}"

    for module in modules:
        monkeypatch.setattr(module, name, value)
