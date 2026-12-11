from app.lib.samples import sample_setup


def test_lists_each_sample_file_once():
    names = sample_setup.sample_filenames()

    assert "CV.pdf" in names
    assert len(names) == len(set(names))
    assert all("/" not in name for name in names)


def test_skips_samples_sharepoint_already_has_ignoring_case():
    missing = sample_setup.missing_sample_filenames(["cv.pdf", "Other.pdf"])

    assert "CV.pdf" not in missing
    assert "CV2.pdf" in missing


def test_uploads_only_missing_samples_that_exist_locally(monkeypatch, tmp_path):
    (tmp_path / "CV.pdf").write_bytes(b"cv")
    (tmp_path / "CV2.pdf").write_bytes(b"cv2")
    uploads = {}
    monkeypatch.setattr(sample_setup, "ensure_app_folder", lambda: None)
    monkeypatch.setattr(sample_setup, "ensure_folders", lambda folder: None)
    monkeypatch.setattr(
        sample_setup,
        "list_folder_files",
        lambda folder: ["CV2.pdf"],
    )
    monkeypatch.setattr(
        sample_setup,
        "upload_bytes",
        lambda path, payload: uploads.update({path: payload}),
    )

    sample_setup.upload_missing_samples(tmp_path)

    assert uploads == {"samples/CV.pdf": b"cv"}
