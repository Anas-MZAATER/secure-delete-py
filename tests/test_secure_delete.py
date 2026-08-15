import sys
import pathlib

import pytest

# Ensure project root is on sys.path so tests can import the module when pytest
# is executed from the repository root.
repo_root = str(pathlib.Path(__file__).resolve().parents[1])
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from secure_delete import python_overwrite, secure_delete
from secure_delete import enforce_size_threshold


def test_python_overwrite_deletes_file(tmp_path):
    p = tmp_path / "t.bin"
    content = b"0123456789" * 1000
    p.write_bytes(content)
    assert p.exists()
    python_overwrite(str(p), passes=2)
    assert not p.exists()


def test_secure_delete_fallback(monkeypatch, tmp_path):
    # Force no native backends (sdelete/shred) by patching shutil.which
    import shutil as _sh

    monkeypatch.setattr(_sh, "which", lambda name: None)

    p = tmp_path / "t2.bin"
    p.write_bytes(b"secretdata")
    secure_delete(str(p), passes=1)
    assert not p.exists()


def test_refuse_directory(tmp_path):
    d = tmp_path / "d"
    d.mkdir()
    with pytest.raises(ValueError):
        secure_delete(str(d), passes=1)


def test_enforce_size_threshold(tmp_path):
    p = tmp_path / "large.bin"
    # create a file slightly larger than 1 MiB
    p.write_bytes(b"0" * (1024 * 1024 + 10))
    # threshold 1 MiB, yes_flag False -> should raise
    with pytest.raises(ValueError):
        enforce_size_threshold(str(p), threshold_mb=1, yes_flag=False)
    # with yes_flag True -> OK
    enforce_size_threshold(str(p), threshold_mb=1, yes_flag=True)


def test_symlink_refused_or_skipped(tmp_path):
    if sys.platform.startswith("win"):
        pytest.skip("symlink creation requires elevated privileges on Windows")

    p = tmp_path / "orig"
    p.write_text("x")
    link = tmp_path / "link"
    link.symlink_to(p)
    with pytest.raises(ValueError):
        secure_delete(str(link), passes=1)
