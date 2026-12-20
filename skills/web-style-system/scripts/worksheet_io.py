"""Local input and artifact integrity checks shared by the worksheet helpers."""

import hashlib
import json
from pathlib import Path
import re


FORBIDDEN_KEY = re.compile(r"password|passwd|secret|credentials?|cookies?|authorization|access[_-]?token|refresh[_-]?token|id[_-]?token|session[_-]?(?:token|cookie|storage)|storageState|auth0UserId", re.I)
SECRET_VALUE = re.compile(r"\b(?:password|passwd|access_token|refresh_token|id_token)\s*[:=]\s*\S+|\bBearer\s+\S{8,}|https?://[^\s/]+:[^\s/@]+@|\bauth0\|[A-Za-z0-9]+", re.I)
TOKEN_VALUE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")


def scan_private(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if FORBIDDEN_KEY.fullmatch(key):
                raise ValueError("Credential or session fields cannot appear in worksheet records.")
            scan_private(item)
    elif isinstance(value, list):
        for item in value:
            scan_private(item)
    elif isinstance(value, str):
        # Every value pattern requires punctuation or whitespace. Fixed token
        # prefixes are case sensitive. Keys above still need their own checks.
        if type(value) is str and value.isalnum():
            return
        possible_token = type(value) is not str or "_" in value or "-----BEGIN " in value
        if SECRET_VALUE.search(value) or (possible_token and TOKEN_VALUE.search(value)):
            raise ValueError("Possible credential or session material in worksheet records.")


def safe_local_path(root, value, suffixes=None):
    if not isinstance(value, str) or not value or re.search(r"[:\\?#\x00-\x1f]", value):
        raise ValueError("Expected a relative local evidence path.")
    relative = Path(value)
    resolved = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not resolved.is_relative_to(root.resolve()):
        raise ValueError("Local evidence path escapes the review folder.")
    if not resolved.is_file() or (suffixes and resolved.suffix.lower() not in suffixes):
        raise ValueError("Local evidence file is missing or has an unsupported extension.")
    return resolved


def file_hash(path):
    # Most receipt artifacts fit in one chunk. Keep reading past short reads
    # and only finalize the digest on explicit EOF.
    digest = hashlib.sha256()
    with path.open("rb", buffering=0) as stream:
        while True:
            chunk = stream.read(65536)
            if chunk == b"":
                return digest.hexdigest()
            if chunk is None:
                raise BlockingIOError("Evidence read would block.")
            digest.update(chunk)


def read_json(path):
    return parse_json(path.read_bytes())


def parse_json(data):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON field: {key}")
            result[key] = value
        return result

    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)


def write_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")
