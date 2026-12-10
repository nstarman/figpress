"""scripts/version.py: a release tag `vYYYY.MM.DD[.N]` and the PyPI version it publishes (the shared
release workflow runs `scripts/version.py check <tag>` before publishing)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

import figpress_apps

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("version", ROOT / "scripts" / "version.py")
version = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(version)


def test_the_tag_maps_to_the_pypi_version():
    assert version.versions("v2026.12.15") == {"pypi": "2026.12.15"}
    assert version.versions("v2026.12.15.2") == {"pypi": "2026.12.15.2"}
    assert version.versions("v2026.11.01.1") == {"pypi": "2026.11.01.1"}  # bug-fix releases start at .1


@pytest.mark.parametrize("bad", ["2026.12.15", "v2026.12", "v2026.12.15.0", "v2026.12.15.x", "figpress-apps/v2026.12.15"])
def test_other_tags_are_refused(bad):
    with pytest.raises(ValueError):
        version.versions(bad)


def test_the_package_version_is_a_release_tag_away():
    assert version.current() == version.versions(f"v{figpress_apps.__version__}")


def test_check_agrees_with_the_package_and_fails_otherwise():
    ok = subprocess.run([sys.executable, str(ROOT / "scripts" / "version.py"), "check", f"v{figpress_apps.__version__}"],
                        capture_output=True, text=True)
    assert ok.returncode == 0, ok.stderr
    bad = subprocess.run([sys.executable, str(ROOT / "scripts" / "version.py"), "check", "v2001.01.01"],
                         capture_output=True, text=True)
    assert bad.returncode == 1 and "does not match" in bad.stderr
