"""Admin look and feel (django-unfold).

Colours come from the public site: orange #e75606 accent, warm brown/cream neutrals.
"""
import os

from django.templatetags.static import static
from django.urls import reverse_lazy


def link(title, icon, model, **extra):
    """Sidebar entry pointing at a model's list page, e.g. model="explorers_place"."""
    return {"title": title, "icon": icon, "link": reverse_lazy(f"admin:{model}_changelist"), **extra}


def section(title, *items):
    return {"title": title, "separator": True, "items": list(items)}


UNFOLD = {
    "SITE_TITLE": "Kisumu Explorers",
    "SITE_HEADER": "Kisumu Explorers",
    "SITE_SUBHEADER": "Website manager",
    "SITE_SYMBOL": "hiking",
    "SITE_URL": os.environ.get("FRONTEND_URL", "http://localhost:5173"),
    "STYLES": [lambda request: static("explorers/admin.css")],
    "BORDER_RADIUS": "12px",
    "COLORS": {
        "base": {
            "50": "oklch(98.5% .004 87)",
            "100": "oklch(95.9% .013 86.8)",
            "200": "oklch(91% .02 86)",
            "300": "oklch(85% .025 86)",
            "400": "oklch(70% .03 88)",
            "500": "oklch(55% .03 90)",
            "600": "oklch(47% .03 91)",
            "700": "oklch(39% .031 91.5)",
            "800": "oklch(29.8% .031 91.7)",
            "900": "oklch(24% .028 92)",
            "950": "oklch(18% .02 92)",
        },
        "primary": {
            "50": "oklch(97.5% .014 55)",
            "100": "oklch(95.2% .03 52)",
            "200": "oklch(90% .06 48)",
            "300": "oklch(83% .11 45)",
            "400": "oklch(73% .16 43)",
            "500": "oklch(67% .19 42)",
            "600": "oklch(63.9% .194 41.3)",
            "700": "oklch(55% .17 40)",
            "800": "oklch(46% .14 40)",
            "900": "oklch(39% .11 40)",
            "950": "oklch(27% .08 40)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            section(
                "Website content",
                link("Trails", "hiking", "explorers_trail"),
                link("Photo gallery", "photo_library", "explorers_galleryphoto"),
                link("Places we've been", "route", "explorers_visitedlocation"),
                link("Categories", "label", "explorers_category"),
            ),
            section(
                "Messages",
                link("Bookings", "event_available", "explorers_booking", badge="explorers.admin.pending_bookings"),
                link("Inquiries", "mail", "explorers_inquiry", badge="explorers.admin.unhandled_inquiries"),
            ),
            section(
                "Team",
                link("Users", "person", "auth_user"),
                link("Groups", "group", "auth_group"),
            ),
        ],
    },
}
