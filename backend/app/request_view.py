class UploadFileData:
    def __init__(self, buffer, originalname, mimetype, size):
        self.buffer = buffer
        self.originalname = originalname
        self.mimetype = mimetype
        self.size = size


class RequestView:
    def __init__(
        self,
        query=None,
        body=None,
        params=None,
        file=None,
        files=None,
        identity=None,
        session_id=None,
    ):
        self.query = query if query is not None else {}
        self.body = body
        self.params = params if params is not None else {}
        self.file = file
        self.files = files
        self.identity = identity
        self.session_id = session_id
