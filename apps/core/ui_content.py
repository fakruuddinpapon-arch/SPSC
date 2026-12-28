"""Static preview content for the Phase 2 Junior and Management shells.

Everything here is interface copy for layout previews. No real member,
guardian or club records are stored in this module.
"""

# ---------------------------------------------------------------------------
# SPSC Junior (child-friendly shell)
# ---------------------------------------------------------------------------

JUNIOR_TILE_ORDER = [
    "profile",
    "sports",
    "activities",
    "achievements",
    "schedule",
    "news",
]

JUNIOR_SECTIONS = {
    "profile": {
        "label": "My Profile",
        "title": "My Profile",
        "icon": "user",
        "message": (
            "This is your private space. Your name, age group and interests "
            "will appear here. Only you, your guardian and authorised club "
            "staff can see your personal details."
        ),
        "note": "You can never see other members' private information here.",
    },
    "sports": {
        "label": "My Sports",
        "title": "My Sports",
        "icon": "trophy",
        "message": (
            "Your teams, practice days and favourite sports will be shown "
            "here with simple pictures and big buttons."
        ),
        "note": "Cricket, football, badminton, swimming, athletics and more.",
    },
    "activities": {
        "label": "My Activities",
        "title": "My Activities",
        "icon": "palette",
        "message": (
            "Drawing, music, culture and creative projects will have a home "
            "here so you can see what you are learning next."
        ),
        "note": "Every small step you take is worth celebrating.",
    },
    "achievements": {
        "label": "My Achievements",
        "title": "My Achievements",
        "icon": "award",
        "message": (
            "Certificates, participation badges and happy club moments will "
            "be collected here for you."
        ),
        "note": "We celebrate effort, teamwork and learning — not only winning.",
    },
    "schedule": {
        "label": "My Schedule",
        "title": "My Schedule",
        "icon": "calendar",
        "message": (
            "Your next practice sessions, workshops and club events will "
            "appear here in one simple list."
        ),
        "note": "Ask your guardian if you need help reading a date.",
    },
    "news": {
        "label": "Club News",
        "title": "Club News",
        "icon": "megaphone",
        "message": (
            "Simple club announcements approved for all members will be "
            "posted here."
        ),
        "note": "There are no private messages for children in SPSC Junior.",
    },
}


# ---------------------------------------------------------------------------
# SPSC Management (administrative shell)
# ---------------------------------------------------------------------------

MANAGEMENT_NAV = [
    ("Overview", ["dashboard"]),
    ("Club", ["members", "sports", "cultural", "community", "events", "attendance"]),
    ("Administration", ["finance", "reports", "settings"]),
]

MANAGEMENT_SECTIONS = {
    "dashboard": {
        "label": "Dashboard",
        "icon": "home",
        "phase": "Phase 2",
        "description": "A clear overview of the club's activities and records.",
        "empty_title": "Your command centre is ready",
        "message": (
            "Live summaries for members, teams, events and finance will "
            "appear here as each module is connected."
        ),
    },
    "members": {
        "label": "Members",
        "icon": "users",
        "phase": "Phase 4",
        "description": "Member registration, unique membership IDs, guardians and private documents.",
        "empty_title": "Member records arrive in Phase 4",
        "message": (
            "This area will manage member profiles, guardian links, membership "
            "categories and protected documents."
        ),
    },
    "sports": {
        "label": "Sports",
        "icon": "trophy",
        "phase": "Phase 5",
        "description": "Sports, teams, age groups, training schedules, matches and player progress.",
        "empty_title": "Sports management arrives in Phase 5",
        "message": (
            "Cricket, football, badminton, swimming, athletics and volleyball "
            "will be configured here with their own rules and records."
        ),
    },
    "cultural": {
        "label": "Cultural",
        "icon": "palette",
        "phase": "Phases 6–7",
        "description": "Creative projects and cultural activities, competitions and portfolios.",
        "empty_title": "Creativity and culture arrive in Phases 6–7",
        "message": (
            "Drawing, music, dance, writing, photography and cultural events "
            "will be organised here with moderated galleries."
        ),
    },
    "community": {
        "label": "Community",
        "icon": "heart",
        "phase": "Phase 8",
        "description": "Announcements, volunteers, community projects and moderated feedback.",
        "empty_title": "Community tools arrive in Phase 8",
        "message": (
            "Approved announcements, volunteer opportunities and suggestions "
            "will be managed here."
        ),
    },
    "events": {
        "label": "Events",
        "icon": "calendar",
        "phase": "Phases 5–7",
        "description": "Club events, activities and schedules in one shared calendar.",
        "empty_title": "Event planning arrives with the activity modules",
        "message": (
            "Training sessions, workshops, matches and cultural programmes "
            "will share a single events calendar."
        ),
    },
    "attendance": {
        "label": "Attendance",
        "icon": "check-circle",
        "phase": "Phases 5–7",
        "description": "Quick attendance records for sessions, events and activities.",
        "empty_title": "Attendance tracking arrives with the activity modules",
        "message": (
            "Coaches and instructors will be able to record attendance for "
            "their sessions and keep guardians informed."
        ),
    },
    "finance": {
        "label": "Finance",
        "icon": "wallet",
        "phase": "Phase 10",
        "description": "Membership fees, donations, expenses, budgets and double-entry accounts.",
        "empty_title": "Finance and accounting arrive in Phase 10",
        "message": (
            "Treasurer-approved transactions, receipts and financial reports "
            "will be managed here with a full audit trail."
        ),
    },
    "reports": {
        "label": "Reports",
        "icon": "chart",
        "phase": "Phase 11",
        "description": "Club reports, analytics and exportable summaries.",
        "empty_title": "Reports arrive after the core modules",
        "message": (
            "Participation, attendance and financial summaries will be built "
            "from real club records once the modules are live."
        ),
    },
    "settings": {
        "label": "Settings",
        "icon": "settings",
        "phase": "Phase 3",
        "description": "Club profile, roles, permissions and organisational preferences.",
        "empty_title": "Settings expand with authentication in Phase 3",
        "message": (
            "User roles, permissions and club configuration will be managed "
            "here by authorised administrators."
        ),
    },
}

MANAGEMENT_SECTION_ORDER = [
    "dashboard",
    "members",
    "sports",
    "cultural",
    "community",
    "events",
    "attendance",
    "finance",
    "reports",
    "settings",
]
