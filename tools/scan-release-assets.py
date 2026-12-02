#!/usr/bin/env python3
"""Download bounded, public release ZIP/PDF assets for a separate ClamAV scan.

Uses only Python's standard library. Never installs or opens an archive, executes
an asset, sends a token, or accepts another repository/API origin. The downloader
is not a malware detector; the workflow runs ClamAV after it succeeds.
"""

import argparse
import json
import os
from pathlib import Path
import re
import ssl
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import (
    HTTPRedirectHandler, HTTPSHandler, ProxyHandler, Request, build_opener,
)


REPOSITORY = "ThoseGormans/web-style-system"
API_ROOT = "https://api.github.com/repos/" + REPOSITORY
DOWNLOAD_ROOT = "https://github.com/" + REPOSITORY + "/releases/download/"
CDN_HOSTS = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}
MAX_ASSET_BYTES = 25 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_METADATA_BYTES = 1024 * 1024
MAX_ASSETS = 20
CHUNK_BYTES = 64 * 1024
TAG = re.compile(r"v?(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)?")
ASSET_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,179}\.(?:zip|pdf)", re.IGNORECASE)
WINDOWS_RESERVED = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.IGNORECASE)


class Refusal(ValueError):
    """An input or response cannot be safely included in this scan."""


def validate_tag(tag):
    if not isinstance(tag, str) or len(tag) > 100 or not TAG.fullmatch(tag):
        raise Refusal("Release tag must be a simple semantic version, such as v0.3.1.")
    return tag


def validate_asset_name(name):
    if (not isinstance(name, str) or not ASSET_NAME.fullmatch(name)
            or ".." in name or WINDOWS_RESERVED.match(name)):
        raise Refusal("Release ZIP/PDF asset has an unsafe filename.")
    return name


def https_parts(url):
    if (not isinstance(url, str) or not url.isascii()
            or any(ord(char) <= 32 or ord(char) == 127 for char in url)
            or "\\" in url):
        raise Refusal("Asset request URL contains unsafe characters.")
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as exc:
        raise Refusal("Asset request URL is malformed.") from exc
    if (parts.scheme != "https" or parts.username is not None
            or parts.password is not None or port not in (None, 443)
            or parts.fragment):
        raise Refusal("Only HTTPS URLs without credentials or fragments are allowed.")
    return parts


def validate_asset_url(url, tag, name):
    expected = DOWNLOAD_ROOT + quote(validate_tag(tag), safe="") + "/" + quote(validate_asset_name(name), safe="")
    https_parts(url)
    if url != expected:
        raise Refusal("Release asset URL does not match this repository, tag and filename.")
    return expected


class GitHubRedirects(HTTPRedirectHandler):
    """Allow only GitHub's known public release CDN; never forward auth."""

    max_redirections = 4
    max_repeats = 2

    def __init__(self, initial_url, is_asset):
        super().__init__()
        self.initial_url = initial_url
        self.is_asset = is_asset

    def validate_target(self, url):
        parts = https_parts(url)
        if not self.is_asset or (url != self.initial_url and parts.hostname not in CDN_HOSTS):
            raise Refusal("Refused a redirect outside GitHub's public release CDN.")

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.validate_target(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_response(url, *, is_asset=False):
    # Ignore proxy environment variables so credentials cannot be inherited.
    # No Authorization/Cookie headers, netrc, Git configuration or token env vars.
    https_parts(url)
    if is_asset:
        parts = url[len(DOWNLOAD_ROOT):].split("/") if url.startswith(DOWNLOAD_ROOT) else []
        if len(parts) != 2:
            raise Refusal("Initial asset request is outside this repository's release path.")
        validate_asset_url(url, *parts)
    elif url != API_ROOT + "/releases/latest":
        prefix = API_ROOT + "/releases/tags/"
        if not url.startswith(prefix):
            raise Refusal("Metadata request is outside this repository's release API.")
        validate_tag(url[len(prefix):])
    handler = GitHubRedirects(url, is_asset)
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=ssl.create_default_context()), handler)
    request = Request(url, headers={
        "User-Agent": "web-style-system-public-release-scan",
        "Accept": "application/octet-stream" if is_asset else "application/vnd.github+json",
    })
    response = opener.open(request, timeout=45)
    if response.status != 200:
        response.close()
        raise Refusal("GitHub did not return a complete successful response.")
    return response


def metadata_endpoint(event, tag):
    if event == "release":
        return API_ROOT + "/releases/tags/" + quote(validate_tag(tag), safe="")
    if event in ("schedule", "workflow_dispatch"):
        if tag:
            raise Refusal("A release tag is accepted only for a published release event.")
        return API_ROOT + "/releases/latest"
    raise Refusal("Release downloads are supported only for release, scheduled or manual scans.")


def select_assets(metadata, expected_tag=""):
    if (not isinstance(metadata, dict) or metadata.get("draft") is not False
            or not isinstance(metadata.get("published_at"), str) or not metadata["published_at"]):
        raise Refusal("The response is not a published release.")
    tag = validate_tag(metadata.get("tag_name"))
    if expected_tag and tag != expected_tag:
        raise Refusal("GitHub returned a different release tag.")
    assets = metadata.get("assets")
    if not isinstance(assets, list) or len(assets) > MAX_ASSETS:
        raise Refusal("Release asset list is missing or exceeds the asset-count limit.")
    selected = []
    seen = set()
    total = 0
    for asset in assets:
        if not isinstance(asset, dict) or not isinstance(asset.get("name"), str):
            raise Refusal("Release asset metadata is malformed.")
        name = asset["name"]
        if not name.lower().endswith((".zip", ".pdf")):
            continue
        validate_asset_name(name)
        if name.casefold() in seen:
            raise Refusal("Release assets have duplicate filenames.")
        seen.add(name.casefold())
        size = asset.get("size")
        if type(size) is not int or not 0 < size <= MAX_ASSET_BYTES:
            raise Refusal("Release asset exceeds the 25 MiB limit or has an invalid size.")
        total += size
        if total > MAX_TOTAL_BYTES:
            raise Refusal("Release assets exceed the 100 MiB total download limit.")
        url = validate_asset_url(asset.get("browser_download_url"), tag, name)
        selected.append((name, size, url))
    if not selected:
        raise Refusal("Published release has no ZIP or PDF assets to scan.")
    return selected


def read_metadata(url, *, fetch=open_response):
    with fetch(url) as response:
        data = response.read(MAX_METADATA_BYTES + 1)
    if len(data) > MAX_METADATA_BYTES:
        raise Refusal("Release metadata exceeds the 1 MiB limit.")
    try:
        return json.loads(data)
    except (ValueError, UnicodeError) as exc:
        raise Refusal("GitHub returned invalid release metadata.") from exc


def download_asset(root, name, expected_size, url, *, fetch=open_response):
    # root is a freshly created, resolved directory. Never extract ZIP contents.
    validate_asset_name(name)
    target = root / name
    if (target.parent.resolve() != root or target.exists() or target.is_symlink()):
        raise Refusal("Asset target escapes the fresh scan directory or already exists.")
    created = False
    try:
        with fetch(url, is_asset=True) as response, target.open("xb") as output:
            created = True
            content_length = response.headers.get("Content-Length")
            if content_length is not None:
                try:
                    length = int(content_length)
                except ValueError as exc:
                    raise Refusal("Asset Content-Length is invalid.") from exc
                if length != expected_size:
                    raise Refusal("Asset Content-Length does not match release metadata.")
            count = 0
            while True:
                chunk = response.read(min(CHUNK_BYTES, expected_size - count + 1))
                if not chunk:
                    break
                count += len(chunk)
                if count > expected_size or count > MAX_ASSET_BYTES:
                    raise Refusal("Asset download exceeded its declared size or the 25 MiB limit.")
                output.write(chunk)
            if count != expected_size:
                raise Refusal("Asset download was incomplete.")
    except BaseException:
        # This single validated leaf is always inside this run's fresh directory.
        if created:
            target.unlink()
        raise
    return target


def download_release(output_dir, event, tag="", *, fetch=open_response):
    endpoint = metadata_endpoint(event, tag)
    assets = select_assets(read_metadata(endpoint, fetch=fetch), tag)
    root = Path(output_dir)
    if root.is_symlink():
        raise Refusal("The release scan directory must be fresh, not a symbolic link.")
    root.mkdir(exist_ok=False)
    root = root.resolve(strict=True)
    paths = []
    for name, size, url in assets:
        paths.append(download_asset(root, name, size, url, fetch=fetch))
        print("Downloaded for ClamAV: " + name + " (" + str(size) + " bytes)")
    print("Downloaded " + str(len(paths)) + " public ZIP/PDF assets. ClamAV must scan them next.")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="A new, nonexistent scan directory.")
    args = parser.parse_args()
    try:
        download_release(args.output, os.environ.get("GITHUB_EVENT_NAME", ""), os.environ.get("RELEASE_TAG", ""))
    except (Refusal, OSError, HTTPError, URLError) as exc:
        # Avoid logging signed CDN URLs or untrusted remote response bodies.
        message = str(exc) if isinstance(exc, Refusal) else type(exc).__name__
        print("Release asset scan preparation failed: " + message, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
