"""Check published instructions, evidence and links against the shipped project."""

from __future__ import annotations

import re
import struct
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

import pytest
import yaml

from auto_kit.paths import EXPECTED_PATTERNS

ROOT = Path(__file__).resolve().parents[1]
DOCS = [
    ROOT / "README.md",
    ROOT / "EVIDENCE.md",
    *sorted((ROOT / "docs").rglob("*.md")),
    *sorted((ROOT / "patterns").glob("*/README.md")),
    *sorted((ROOT / "examples").rglob("*.md")),
]
BANNED_WORDING = re.compile(
    r"\b(wip|work in progress|coming soon|prototype|alpha|beta|tbd|under construction)\b"
    r"|upwork|proposal|proof[- ]of[- ]work|/Users/|portfolio",
    re.IGNORECASE,
)


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_published_docs(doc: Path) -> None:
    content = doc.read_text(encoding="utf-8")
    assert not BANNED_WORDING.search(content), f"Review unfinished or private copy in {doc}"
    for link in re.findall(r"\]\(([^)\s]+)\)", content):
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        target = (doc.parent / unquote(url.path)).resolve()
        assert target.is_relative_to(ROOT) and target.exists(), f"{doc.name}: {link}"
        if re.fullmatch(r"L\d+(-L\d+)?", url.fragment):
            lines = [int(n) for n in re.findall(r"\d+", url.fragment)]
            assert 0 < lines[0] <= lines[-1] <= len(target.read_text().splitlines()), link


def test_readme_evidence() -> None:
    readme = (ROOT / "README.md").read_text()
    images = {path: alt for alt, path in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", readme)}
    diagram = "docs/screenshots/execution.svg"
    capture = "docs/screenshots/cli.png"
    for path in (diagram, capture):
        assert images[path].strip(), f"Missing description for {path}"
    svg = ElementTree.parse(ROOT / diagram).getroot()
    for tag in ("title", "desc"):
        assert svg.findtext(f"{{http://www.w3.org/2000/svg}}{tag}")
    with (ROOT / capture).open("rb") as image:
        header = image.read(24)
    assert header.startswith(b"\x89PNG\r\n\x1a\n")
    width, height = struct.unpack(">II", header[16:24])
    assert width >= 700 and height >= 300
    assert (ROOT / "LICENSE").is_file()


def test_pattern_index_and_companion_references() -> None:
    index = (ROOT / "docs/pattern-index.md").read_text()
    for pattern in EXPECTED_PATTERNS:
        assert pattern in index
    for project in ("api-webhook-bridge", "automation-debugger"):
        guide = ROOT / "docs/case-studies" / f"{project}.md"
        assert f"https://github.com/stefan-mcf/{project}" in guide.read_text()


def test_local_compose_uses_a_catalogue_health_check() -> None:
    compose = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    api = compose["services"]["automation-kit-api"]
    assert api["ports"] == ["127.0.0.1:8000:8000"]
    assert api["environment"]["AUTO_KIT_USE_LIVE_SERVICES"] == "false"
    assert "auto_kit.api:app" in api["command"]
    assert "/patterns" in api["healthcheck"]["test"][-1]


def test_ci_exercises_the_installed_runtime() -> None:
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    steps = workflow["jobs"]["regression"]["steps"]
    commands = "\n".join(step.get("run", "") for step in steps)
    for check in (
        "python -m pytest", "ruff check", "mypy src", "pip wheel",
        "auto-kit validate-all", "auto-kit mcp-validate",
        "docker compose up", "csv-to-crm/run",
    ):
        assert check in commands


def test_env_example_contains_empty_secret_placeholders() -> None:
    env_example = (ROOT / ".env.example").read_text()
    assert re.search(r"^COMFY_CLOUD_API_KEY=$", env_example, re.MULTILINE)
    assert "***" not in env_example
    assert "AUTO_KIT_USE_LIVE_SERVICES=false" in env_example
