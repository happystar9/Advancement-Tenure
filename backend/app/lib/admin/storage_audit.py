def compute_discrepancies(db_rows, disk_files):
    rows = db_rows if isinstance(db_rows, list) else []
    files = disk_files if isinstance(disk_files, list) else []
    disk_set = set(files)
    db_path_set = {row.get("filePath") for row in rows}
    missing_files = [row for row in rows if row.get("filePath") not in disk_set]
    orphan_files = [filename for filename in files if filename not in db_path_set]

    return {"missingFiles": missing_files, "orphanFiles": orphan_files}
