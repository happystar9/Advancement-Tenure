from typing import Any

from psycopg.errors import UniqueViolation
from pydantic import BaseModel

from app.db import with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_lookup import ensure_dossier_id
from app.repositories.row_values import prop


class Folder(BaseModel):
    id: Any
    name: Any
    categoryId: Any
    parentId: Any


def to_folder(row):
    return Folder(
        id=row["id"],
        name=row["name"],
        categoryId=row["category_id"],
        parentId=row["parent_id"],
    ).model_dump()


async def find_folder_row(client, folder_id):
    result = await client.query(
        """SELECT id, dossier_id, category_id, parent_id, name
     FROM dossier_folder
     WHERE id = $1""",
        [folder_id],
    )

    return result.rows[0] if result.rows else None


async def find_named_folder(client, dossier_id, category_id, parent_id, name):
    if parent_id is None:
        result = await client.query(
            """SELECT id
       FROM dossier_folder
       WHERE dossier_id = $1
         AND category_id = $2
         AND parent_id IS NULL
         AND lower(name) = lower($3)""",
            [dossier_id, category_id, name],
        )

        return result.rows[0]["id"] if result.rows else None

    result = await client.query(
        """SELECT id
     FROM dossier_folder
     WHERE parent_id = $1
       AND lower(name) = lower($2)""",
        [parent_id, name],
    )

    return result.rows[0]["id"] if result.rows else None


async def insert_dossier_folder(faculty_id, category_id, parent_folder_id, name):
    async def insert_folder(client):
        dossier_id = await ensure_dossier_id(client, faculty_id)

        if parent_folder_id:
            parent = await find_folder_row(client, parent_folder_id)

            if (
                not parent
                or parent["dossier_id"] != dossier_id
                or parent["category_id"] != category_id
            ):
                raise HttpError(400, "Invalid parent folder")

        try:
            async with client.savepoint():
                result = await client.query(
                    """INSERT INTO dossier_folder (dossier_id, category_id, parent_id, name)
         VALUES ($1, $2, $3, $4)
         RETURNING id, name, category_id, parent_id""",
                    [dossier_id, category_id, parent_folder_id, name],
                )
        except UniqueViolation:
            raise HttpError(400, "A folder with this name already exists")

        return {
            "dossierId": dossier_id,
            "folder": to_folder(result.rows[0]),
        }

    return await with_transaction(insert_folder)


async def ensure_named_folder(client, dossier_id, category_id, parent_id, name, cache):
    key = f"{parent_id if parent_id is not None else 'root'}:{name.lower()}"

    if key in cache:
        return cache[key]

    existing_id = await find_named_folder(
        client, dossier_id, category_id, parent_id, name
    )

    if existing_id:
        cache[key] = existing_id
        return existing_id

    # Another upload may create the same folder first; then that folder is reused.
    try:
        async with client.savepoint():
            created = await client.query(
                """INSERT INTO dossier_folder (dossier_id, category_id, parent_id, name)
       VALUES ($1, $2, $3, $4)
       RETURNING id""",
                [dossier_id, category_id, parent_id, name],
            )
    except UniqueViolation:
        retry_id = await find_named_folder(
            client, dossier_id, category_id, parent_id, name
        )

        if not retry_id:
            raise

        cache[key] = retry_id
        return retry_id

    folder_id = created.rows[0]["id"]
    cache[key] = folder_id

    return folder_id


async def ensure_folder_chain(
    client, dossier_id, category_id, parent_folder_id, folder_names, cache
):
    parent_id = parent_folder_id if parent_folder_id is not None else None

    for name in folder_names:
        parent_id = await ensure_named_folder(
            client, dossier_id, category_id, parent_id, name, cache
        )

    return parent_id


async def insert_doc_in_folder(
    client,
    faculty_id,
    dossier_id,
    category_id,
    folder_id,
    name,
    doc_type_id,
    file_path,
    file_modified_at=None,
):
    doc_result = await client.query(
        """INSERT INTO doc (
        doctype_id,
        category_id,
        faculty_id,
        name,
        file_path,
        is_submitted,
        created_by_faculty_id,
        updated_by_faculty_id,
        folder_id,
        file_modified_at
     )
     VALUES ($1, $2, $3, $4, $5, FALSE, $3, $3, $6, $7)
     RETURNING id, name, is_submitted, created_at""",
        [doc_type_id, category_id, faculty_id, name, file_path, folder_id, file_modified_at],
    )

    doc = doc_result.rows[0]

    await client.query(
        """INSERT INTO dossier_doc (dossier_id, doc_id)
     VALUES ($1, $2)""",
        [dossier_id, doc["id"]],
    )

    return doc


async def insert_dossier_folder_upload(
    faculty_id, category_id, parent_folder_id, uploads
):
    async def insert_uploads(client):
        dossier_id = await ensure_dossier_id(client, faculty_id)

        if parent_folder_id:
            parent = await find_folder_row(client, parent_folder_id)

            if (
                not parent
                or parent["dossier_id"] != dossier_id
                or parent["category_id"] != category_id
            ):
                raise HttpError(400, "Invalid parent folder")

        cache = {}
        docs = []

        for upload in uploads:
            folder_id = await ensure_folder_chain(
                client,
                dossier_id,
                category_id,
                parent_folder_id if parent_folder_id is not None else None,
                prop(upload, "folderNames"),
                cache,
            )

            doc = await insert_doc_in_folder(
                client,
                faculty_id,
                dossier_id,
                category_id,
                folder_id,
                prop(upload, "name"),
                prop(upload, "docTypeId"),
                prop(upload, "filePath"),
                prop(upload, "fileModifiedAt"),
            )

            docs.append(doc)

        return {"dossierId": dossier_id, "docs": docs}

    return await with_transaction(insert_uploads)
