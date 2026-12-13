"""Complete SHA-256 evidence reads with small per-reader memory bounds."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from worksheet_io import file_hash


class HashReads(unittest.TestCase):
    def test_exact_boundaries_and_changed_tail(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'report.pdf'
            for length in (0, 1, 65535, 65536, 65537, 262144, 1048581):
                with self.subTest(length=length):
                    data = b'x' * length
                    path.write_bytes(data)
                    self.assertEqual(file_hash(path), sha256(data).hexdigest())
                    path.write_bytes(data + b'y')
                    self.assertEqual(file_hash(path), sha256(data + b'y').hexdigest())

    def test_short_reads_and_late_io_errors(self):
        class Fragments(BytesIO):
            def read(self, size=-1):
                if not 0 < size <= 65536:
                    raise AssertionError('Expected a bounded read')
                return super().read(min(37, size))

        data = bytes(range(256))*280
        path = Mock()
        path.open.return_value = Fragments(data)
        self.assertEqual(file_hash(path), sha256(data).hexdigest())
        path.open.assert_called_once_with('rb', buffering=0)
        stream = Fragments(data)
        stream.read = Mock(side_effect=[b'first', b'second', OSError('interrupted')])
        path.open.return_value = stream
        with self.assertRaises(OSError):
            file_hash(path)
        self.assertTrue(stream.closed)
        stalled = Fragments(data)
        stalled.read = Mock(side_effect=[b'first', None])
        path.open.return_value = stalled
        with self.assertRaises(BlockingIOError):
            file_hash(path)
        self.assertTrue(stalled.closed)
