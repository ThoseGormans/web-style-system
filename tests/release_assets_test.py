"""Offline refusal-path tests for the public release scan downloader."""

import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "tools/scan-release-assets.py"
spec = importlib.util.spec_from_file_location("release_assets", SCRIPT)
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


def asset(name="web-style-system-0.3.1.zip", size=4):
    return {"name": name, "size": size, "browser_download_url": scanner.DOWNLOAD_ROOT + "v0.3.1/" + name}


def release(*assets):
    return {"tag_name": "v0.3.1", "draft": False, "published_at": "2026-12-01T12:00:00Z", "assets": list(assets)}


class Response(io.BytesIO):
    def __init__(self, data, length=None):
        super().__init__(data)
        self.headers = {} if length is None else {"Content-Length": str(length)}


class ReleaseAssetTests(unittest.TestCase):
    def test_transport_refuses_external_origins_before_opening_a_connection(self):
        with patch.object(scanner, "build_opener") as opener:
            for url, is_asset in (
                ("https://evil.example/releases/latest", False),
                (scanner.API_ROOT + "/issues", False),
                (scanner.API_ROOT + "/releases/tags/../../other", False),
                ("https://evil.example/file.zip", True),
                ("https://github.com/other/repo/releases/download/v0.3.1/file.zip", True),
            ):
                with self.subTest(url=url), self.assertRaises(scanner.Refusal):
                    scanner.open_response(url, is_asset=is_asset)
            opener.assert_not_called()

    def test_downloads_only_zip_pdf_and_keeps_archives_unopened(self):
        payload = release(asset(), asset("STYLE-PREVIEW.pdf"), asset("SHA256SUMS"))
        requests = []

        def fetch(url, *, is_asset=False):
            requests.append((url, is_asset))
            return Response(b"demo", 4) if is_asset else Response(json.dumps(payload).encode())

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "assets"
            with patch("sys.stdout", new_callable=io.StringIO):
                paths = scanner.download_release(out, "release", "v0.3.1", fetch=fetch)
            self.assertEqual([path.name for path in paths], ["web-style-system-0.3.1.zip", "STYLE-PREVIEW.pdf"])
            self.assertEqual([path.read_bytes() for path in paths], [b"demo", b"demo"])
            self.assertEqual(len(list(out.iterdir())), 2)
            self.assertEqual(requests[0], (scanner.API_ROOT + "/releases/tags/v0.3.1", False))
            self.assertTrue(all(is_asset for _, is_asset in requests[1:]))

    def test_manual_and_scheduled_use_only_fixed_latest_endpoint(self):
        for event in ("workflow_dispatch", "schedule"):
            self.assertEqual(scanner.metadata_endpoint(event, ""), scanner.API_ROOT + "/releases/latest")
            with self.assertRaises(scanner.Refusal):
                scanner.metadata_endpoint(event, "v0.3.1")
        for event in ("pull_request", "push", "pull_request_target", "unknown"):
            with self.assertRaises(scanner.Refusal):
                scanner.metadata_endpoint(event, "")

    def test_release_tags_cannot_be_shell_code_or_path_components(self):
        for tag in ("v0.3.1;id", "$(id)", "v0.3.1/other", "../v0.3.1", "v0.3.1\n", "v0.3.1%2fother", "main", ""):
            with self.subTest(tag=tag), self.assertRaises(scanner.Refusal):
                scanner.metadata_endpoint("release", tag)

    def test_refuses_traversal_encoded_paths_control_chars_and_device_names(self):
        for name in ("../outside.pdf", "..\\outside.zip", "a/evil.pdf", "a\\evil.zip", "C:evil.zip", "%2e%2e.pdf", "a\n.pdf", "CON.pdf", "NUL.zip", "foo..pdf", ".hidden.pdf", "x.pdf ", "é.pdf"):
            with self.subTest(name=name), self.assertRaises(scanner.Refusal):
                scanner.select_assets(release(asset(name)))

    def test_asset_urls_must_match_repository_tag_and_name(self):
        valid = asset()
        for url in (
            valid["browser_download_url"].replace("https:", "http:"),
            valid["browser_download_url"].replace("github.com", "github.com.evil.example"),
            valid["browser_download_url"].replace("github.com", "evil@github.com"),
            valid["browser_download_url"].replace("ThoseGormans", "other-owner"),
            valid["browser_download_url"].replace("v0.3.1/", "v0.3.2/"),
            valid["browser_download_url"] + "?download=1",
            valid["browser_download_url"] + "#fragment",
            valid["browser_download_url"].replace("github.com/", "github.com:444/"),
            valid["browser_download_url"].replace("/releases/", "/%2e%2e/releases/"),
        ):
            candidate = dict(valid, browser_download_url=url)
            with self.subTest(url=url), self.assertRaises(scanner.Refusal):
                scanner.select_assets(release(candidate))

    def test_redirects_cannot_leave_https_github_asset_cdns(self):
        redirects = scanner.GitHubRedirects(asset()["browser_download_url"], True)
        redirects.validate_target("https://release-assets.githubusercontent.com/path?signature=synthetic")
        redirects.validate_target("https://objects.githubusercontent.com/path?signature=synthetic")
        for url in ("http://release-assets.githubusercontent.com/path", "https://evil.example/path", "https://release-assets.githubusercontent.com.evil.example/path", "https://user:password@release-assets.githubusercontent.com/path", "https://release-assets.githubusercontent.com:444/path", "https://github.com/other/repo/releases/download/a/b.zip", "file:///tmp/x.zip", "https://release-assets.githubusercontent.com/path\n"):
            with self.subTest(url=url), self.assertRaises(scanner.Refusal):
                redirects.validate_target(url)
        with self.assertRaises(scanner.Refusal):
            scanner.GitHubRedirects(scanner.API_ROOT + "/releases/latest", False).validate_target("https://github.com/")

    def test_rejects_drafts_mismatched_tags_duplicates_and_empty_coverage(self):
        cases = [
            dict(release(asset()), draft=True),
            dict(release(asset()), published_at=None),
            release(),
            release(asset("SHA256SUMS")),
            release(asset(), asset("WEB-STYLE-SYSTEM-0.3.1.ZIP")),
            dict(release(asset()), assets="wrong shape"),
        ]
        for payload in cases:
            with self.subTest(payload=payload), self.assertRaises(scanner.Refusal):
                scanner.select_assets(payload)
        with self.assertRaises(scanner.Refusal):
            scanner.select_assets(release(asset()), "v0.3.2")

    def test_oversize_metadata_assets_total_and_count_refused_before_fetch(self):
        for size in (0, -1, True, "4", scanner.MAX_ASSET_BYTES + 1):
            with self.subTest(size=size), self.assertRaises(scanner.Refusal):
                scanner.select_assets(release(asset(size=size)))
        with self.assertRaises(scanner.Refusal):
            scanner.select_assets(release(*(asset(str(i) + ".zip", scanner.MAX_ASSET_BYTES) for i in range(5))))
        with self.assertRaises(scanner.Refusal):
            scanner.select_assets(release(*(asset(str(i) + ".zip") for i in range(scanner.MAX_ASSETS + 1))))
        with self.assertRaises(scanner.Refusal):
            scanner.read_metadata(scanner.API_ROOT + "/releases/latest", fetch=lambda _: Response(b" " * (scanner.MAX_METADATA_BYTES + 1)))

    def test_size_mismatch_oversize_stream_and_truncation_leave_no_asset(self):
        for data, length in ((b"12345", None), (b"12", None), (b"1234", "5"), (b"1234", "invalid")):
            with self.subTest(data=data, length=length), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                with self.assertRaises(scanner.Refusal):
                    scanner.download_asset(root, "sample.pdf", 4, asset()["browser_download_url"], fetch=lambda *args, **kwargs: Response(data, length))
                self.assertEqual(list(root.iterdir()), [])

    def test_download_does_not_overwrite_existing_scan_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "marker.txt"
            marker.write_text("preserve")
            fetch = lambda _: Response(json.dumps(release(asset())).encode())
            with self.assertRaises(FileExistsError):
                scanner.download_release(root, "schedule", fetch=fetch)
            self.assertEqual(marker.read_text(), "preserve")

    def test_download_does_not_overwrite_existing_asset_or_escape_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            target = root / "sample.pdf"
            target.write_bytes(b"preserve")
            with self.assertRaises(scanner.Refusal):
                scanner.download_asset(root, "sample.pdf", 4, asset()["browser_download_url"])
            with self.assertRaises(scanner.Refusal):
                scanner.download_asset(root, "../outside.pdf", 4, asset()["browser_download_url"])
            self.assertEqual(target.read_bytes(), b"preserve")


if __name__ == "__main__":
    unittest.main()
