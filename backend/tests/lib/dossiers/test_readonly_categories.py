import pytest

from app.lib.dossiers.dossier_categories import readonly_upload_error


@pytest.mark.parametrize("label", ["Action Plan for Faculty (Form E)", "Annual Evaluations", "MOUs/LOAs"])
def test_faculty_cannot_upload_into_read_only_sections(label):
    assert readonly_upload_error(label) == f"{label} files cannot be uploaded"


def test_regular_sections_accept_uploads():
    assert readonly_upload_error("Current curriculum vitae") == ""
