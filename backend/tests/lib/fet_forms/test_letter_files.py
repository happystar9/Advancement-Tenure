from app.lib.fet_forms.letter_files import (
    archived_lor_name,
    archived_response_texts,
    attachment_file_name,
    next_version,
    response_archive_moves,
    response_folder_name,
    response_text,
    stale_response_texts,
)

FOLDER_PATHS = [
    "LoR.pdf",
    "v1-LoR.pdf",
    "Candidate response/response.txt",
    "Candidate response/v1-response.txt",
    "Chair response/notes.pdf",
    "Unrelated/response.txt",
]


def test_first_archive_is_version_one():
    assert next_version([]) == 1
    assert next_version(["LoR.pdf", "Chair response/response.txt"]) == 1


def test_next_version_counts_letters_and_responses():
    paths = [
        "LoR.pdf",
        "v1-LoR.pdf",
        "v2-LoR.pdf",
        "Dean response/v3-response.txt",
    ]

    assert next_version(paths) == 4


def test_archived_letter_keeps_its_extension():
    assert archived_lor_name("Jane Doe/Reviews/FET Tenure 2026/Letters/old letter.PDF", 2) == "v2-LoR.pdf"
    assert archived_lor_name("Letters/LoR.pdf", 1) == "v1-LoR.pdf"


def test_only_current_attachments_are_moved():
    assert response_archive_moves(FOLDER_PATHS, 2) == [
        ("Chair response/notes.pdf", "Chair response/v2-notes.pdf"),
    ]


def test_current_response_texts_are_replaced_not_moved():
    assert stale_response_texts(FOLDER_PATHS) == ["Candidate response/response.txt"]


def test_archived_texts_come_from_every_submitted_response():
    responses = [
        {"authorRole": "candidate", "authorName": "Ann Lee", "isSubmitted": True, "content": "Thanks."},
        {"authorRole": "chair", "authorName": "Bo Kim", "isSubmitted": True, "content": "Agreed."},
        {"authorRole": "dean", "authorName": "Cy Fox", "isSubmitted": False, "content": "Draft"},
    ]

    texts = archived_response_texts(responses, 3)

    assert [path for path, _text in texts] == [
        "Candidate response/v3-response.txt",
        "Chair response/v3-response.txt",
    ]
    assert "From: Bo Kim (Department Chair)" in texts[1][1]
    assert texts[1][1].endswith("Agreed.\n")


def test_each_office_gets_its_own_response_folder():
    assert response_folder_name("candidate") == "Candidate response"
    assert response_folder_name("chair") == "Chair response"
    assert response_folder_name("dean") == "Dean response"
    assert response_folder_name("admin") == "Other responses"


def test_attachments_never_take_a_reserved_name():
    assert attachment_file_name("Response.TXT") == "file-Response.txt"
    assert attachment_file_name("v2-notes.pdf") == "file-v2-notes.pdf"
    assert attachment_file_name("notes.pdf") == "notes.pdf"


def test_response_text_names_the_author_and_office():
    text = response_text("Jane Doe", "chair", "2026-11-19T15:00:00.000Z", "I agree.")

    assert "From: Jane Doe (Department Chair)" in text
    assert "Submitted: 2026-11-19T15:00:00.000Z" in text
    assert text.endswith("I agree.\n")


def test_response_text_without_content_points_to_the_files():
    text = response_text("Jane Doe", "dean", None, "   ")

    assert "See the attached files" in text
