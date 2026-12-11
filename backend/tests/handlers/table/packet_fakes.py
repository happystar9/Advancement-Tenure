from types import SimpleNamespace

REVIEW = {"id": 7, "candidateId": 12, "candidateName": "Riley Bradshaw"}
OPEN_LETTER = {"isAtForward": False, "isEndedEarly": False}


def rows(*items):
    return SimpleNamespace(rows=list(items), rowCount=len(items))


def updated(count=1):
    return SimpleNamespace(rows=[], rowCount=count)
