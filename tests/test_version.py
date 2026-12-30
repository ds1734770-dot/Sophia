"""
One version everywhere: the app, the package and the installers.
"""

import re
from pathlib import Path

from app import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_package_and_app_versions_match():

    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert re.search(r'^version = "([^"]+)"', text, re.MULTILINE)[1] == __version__


def test_installers_install_this_version():

    for name in ("install.sh", "install.ps1"):

        text = (ROOT / name).read_text(encoding="utf-8")

        assert f"v{__version__}" in text, name
        assert not re.findall(r"v\d+\.\d+\.\d+", text.replace(f"v{__version__}", "")), name


def test_the_readme_installs_this_version():

    text = (ROOT / "README.md").read_text(encoding="utf-8")

    versions = set(re.findall(r"/Sophia/(?:blob/|releases/tag/)?(v\d+\.\d+\.\d+)/?", text))

    assert versions == {f"v{__version__}"}


def test_the_changelog_lists_this_version():

    assert f"## [{__version__}]" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
