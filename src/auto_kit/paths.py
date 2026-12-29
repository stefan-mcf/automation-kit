"""Shared resource paths for a source checkout or an installed wheel."""

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
# Wheels carry the pattern and documentation trees inside auto_kit.
# An editable install reads the same files at the top of the source checkout.
RESOURCE_ROOT = PACKAGE_ROOT
if PACKAGE_ROOT.parent.name == "src" and not (PACKAGE_ROOT / "patterns").is_dir():
    RESOURCE_ROOT = PACKAGE_ROOT.parents[1]
PATTERNS_ROOT = RESOURCE_ROOT / "patterns"
EXPECTED_PATTERNS = frozenset(
    {
        "calendar-booking",
        "csv-to-crm",
        "email-parser",
        "lead-enrichment",
        "product-creative-pack",
        "slack-alerts",
        "webhook-router",
    }
)
