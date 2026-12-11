from app.errors import HttpError
from app.lib.fet_forms.review_form_access import require_actor
from app.lib.samples.shared_samples import (
    find_shared_sample,
    is_dossier_sample,
    record_sample_view,
    sample_web_url,
)


async def handle_get_dossier_sample(req):
    sample = find_shared_sample(req.params.get("sampleId"))

    if not is_dossier_sample(sample):
        raise HttpError(404, "Sample not found")

    await require_actor(req)
    url = await sample_web_url(sample)

    await record_sample_view(req, sample)

    return {"status": 302, "url": url}
