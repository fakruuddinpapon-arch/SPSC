"""Template tag that resolves official brand assets with placeholder fallback.

Drop a real file such as ``static/images/brand/logo-primary.png`` and the
placeholder under ``static/images/brand/placeholders/`` is replaced
automatically — no template edits needed.
"""
import re
from pathlib import Path

from django import template
from django.conf import settings
from django.templatetags.static import static

register = template.Library()

ASSET_NAME_RE = re.compile(r"^[a-z0-9-]+$")
REAL_ASSET_EXTENSIONS = (".svg", ".png", ".webp")


@register.simple_tag
def brand_asset(name):
    if not ASSET_NAME_RE.fullmatch(name or ""):
        raise ValueError("Invalid brand asset name.")
    brand_dir = Path(settings.BASE_DIR) / "static" / "images" / "brand"
    for extension in REAL_ASSET_EXTENSIONS:
        if (brand_dir / f"{name}{extension}").is_file():
            return static(f"images/brand/{name}{extension}")
    return static(f"images/brand/placeholders/{name}.svg")
