"""Create a directory link between disposable fixtures without administrator rights."""
from contextlib import contextmanager
import os


@contextmanager
def directory_link(link, target):
    if os.name == 'nt':
        import _winapi
        _winapi.CreateJunction(str(target.resolve(strict=True)), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)
    try:
        yield
    finally:
        if os.name == 'nt':
            link.rmdir()
        else:
            link.unlink()
