"""Locate standard Olist CSVs in raw or nested ZIP files."""
from pathlib import PurePosixPath

def archive_member(archive, filename):
    matches = [
        path for path in archive.namelist()
        if PurePosixPath(path).name == filename and "__MACOSX" not in PurePosixPath(path).parts
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one {filename} in archive, found {matches}")
    return matches[0]
