"""In-memory SharePoint for integration tests. Replaces only the Graph calls inside
`file_store`, so every handler and repository above it runs for real."""

from app.lib.docs import file_store

FAKE_PDF = b"%PDF-1.4 fake render"


class FakeSharePoint:
    def __init__(self):
        self.files = {}
        self.folders = set()

    def upload_bytes(self, path, payload):
        self.files[path] = bytes(payload)

    def download_bytes(self, path, convert_to=None):
        if convert_to == "pdf":
            return FAKE_PDF

        if path not in self.files:
            raise OSError("File not found")

        return self.files[path]

    def remove_file(self, path):
        self.files.pop(path, None)

    def ensure_folders(self, folder):
        self.folders.add(folder)

    def item_exists(self, path):
        return path in self.files

    def move_item(self, source, dest):
        self.files[dest] = self.files.pop(source)

    def list_filenames(self):
        return sorted(self.files)

    def list_folder_files(self, folder):
        prefix = f"{folder}/"

        return sorted(path[len(prefix):] for path in self.files if path.startswith(prefix))

    def install(self, monkeypatch):
        for name in (
            "upload_bytes",
            "download_bytes",
            "remove_file",
            "ensure_folders",
            "item_exists",
            "move_item",
            "list_filenames",
            "list_folder_files",
        ):
            monkeypatch.setattr(file_store, name, getattr(self, name))
