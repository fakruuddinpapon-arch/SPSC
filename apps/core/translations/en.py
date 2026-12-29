"""English UI copy catalog for SPSC ICMS.

Keys are shared with ``bn.py``; a test enforces parity between the catalogs.
"""

MESSAGES = {
    # Common ---------------------------------------------------------------
    "common.not_specified": "Not specified",
    "common.not_linked": "Not linked",
    "common.not_set": "Not set",
    "common.not_recorded": "Not recorded",
    "common.choose": "Choose…",
    "common.optional": "optional",
    "common.cancel": "Cancel",
    "common.save": "Save",
    "common.back": "Back",
    "common.back_to_home": "Back to homepage",
    "common.back_to_website": "Back to club website",
    "common.back_to_dashboard": "Back to dashboard",
    "common.dashboard": "Dashboard",
    "common.language": "Language",
    "common.skip_to_content": "Skip to main content",
    "common.log_out": "Log out",
    "common.log_in": "Log in",
    "common.view": "View",
    "common.edit": "Edit",
    "common.remove": "Remove",
    "common.yes": "Yes",
    "common.no": "No",
    # Brand ----------------------------------------------------------------
    "brand.club_name": "Star Private Sporting Club",
    "brand.sub": "Austagram, Kishoreganj · Est. 2024",
    "brand.est": "Established 2024",
    "brand.motto": "From Tara to STAR — Preserving Our Roots, Building Our Future.",
    "brand.location_alt": "Austagram, Kishoreganj location mark",
    "brand.location_line1": "Austagram, Kishoreganj",
    "brand.location_line2": "Bangladesh",
    # Public navigation + footer --------------------------------------------
    "nav.main_label": "Main navigation",
    "nav.home": "Home",
    "nav.junior": "SPSC Junior",
    "nav.management": "SPSC Management",
    "nav.legacy": "Legacy",
    "footer.explore": "Explore",
    "footer.legacy_link": "The Legacy Behind STAR",
    "footer.copyright": "© {year} Star Private Sporting Club.",
    "footer.privacy": "Member and guardian information is kept private.",
    # Login -----------------------------------------------------------------
    "login.title": "Log in | Star Private Sporting Club",
    "login.eyebrow": "Member & Staff Access",
    "login.heading": "Welcome back",
    "login.lead": "Sign in to open your SPSC space.",
    "login.locked": "Too many failed login attempts. Please wait a few minutes and try again.",
    "login.username": "Username",
    "login.password": "Password",
    "login.submit": "Log in",
    "login.note": "Never share your password. Children should ask a guardian for help.",
    "login.username_placeholder": "Your username",
    "login.password_placeholder": "Your password",
    "login.error_invalid": "Those details did not match. Please check your username and password and try again.",
    "login.error_inactive": "This account is not active. Please contact the club office.",
    # SPSC Junior shell -----------------------------------------------------
    "junior.brand": "SPSC Junior",
    "junior.dashboard.title": "My Home | SPSC Junior",
    "junior.hello": "Hello, Star!",
    "junior.lead": "Welcome to your club space. Choose a big button to begin.",
    "junior.member_line": "{name} · SPSC Junior",
    "junior.heading": "What would you like to do?",
    "junior.grid_label": "SPSC Junior sections",
    "junior.news_title": "Club News",
    "junior.news_empty": "No new notices yet. Club announcements approved for everyone will appear here.",
    "junior.private_note": "Your private SPSC Junior space.",
    "junior.placeholder_note": "Preview interface — no real member data is shown.",
    "junior.back_home": "Back to my home",
    "junior.footer_privacy": "Your private information is always protected.",
    "junior.tile.profile": "My Profile",
    "junior.tile.sports": "My Sports",
    "junior.tile.activities": "My Activities",
    "junior.tile.achievements": "My Achievements",
    "junior.tile.schedule": "My Schedule",
    "junior.tile.news": "Club News",
    # Junior section placeholders -------------------------------------------
    "junior.section.profile.label": "My Profile",
    "junior.section.profile.title": "My Profile",
    "junior.section.profile.message": (
        "This is your private space. Your name, age group and interests "
        "will appear here. Only you, your guardian and authorised club "
        "staff can see your personal details."
    ),
    "junior.section.profile.note": "You can never see other members' private information here.",
    "junior.section.sports.label": "My Sports",
    "junior.section.sports.title": "My Sports",
    "junior.section.sports.message": (
        "Your teams, practice days and favourite sports will be shown "
        "here with simple pictures and big buttons."
    ),
    "junior.section.sports.note": "Cricket, football, badminton, swimming, athletics and more.",
    "junior.section.activities.label": "My Activities",
    "junior.section.activities.title": "My Activities",
    "junior.section.activities.message": (
        "Drawing, music, culture and creative projects will have a home "
        "here so you can see what you are learning next."
    ),
    "junior.section.activities.note": "Every small step you take is worth celebrating.",
    "junior.section.achievements.label": "My Achievements",
    "junior.section.achievements.title": "My Achievements",
    "junior.section.achievements.message": (
        "Certificates, participation badges and happy club moments will "
        "be collected here for you."
    ),
    "junior.section.achievements.note": "We celebrate effort, teamwork and learning — not only winning.",
    "junior.section.schedule.label": "My Schedule",
    "junior.section.schedule.title": "My Schedule",
    "junior.section.schedule.message": (
        "Your next practice sessions, workshops and club events will "
        "appear here in one simple list."
    ),
    "junior.section.schedule.note": "Ask your guardian if you need help reading a date.",
    "junior.section.news.label": "Club News",
    "junior.section.news.title": "Club News",
    "junior.section.news.message": (
        "Simple club announcements approved for all members will be "
        "posted here."
    ),
    "junior.section.news.note": "There are no private messages for children in SPSC Junior.",
    # Junior profile / guardian / child / staff notice ----------------------
    "junior.profile.eyebrow": "SPSC Junior",
    "junior.profile.title": "My Profile",
    "junior.profile.lead": "This is your private profile, {name}.",
    "junior.profile.guardians_title": "My guardians",
    "junior.profile.note_member": (
        "Only you, your guardian and authorised club staff can see your profile. "
        "You can never see other members' private information here."
    ),
    "junior.profile.not_linked": (
        "Your member profile is not linked to this login yet. "
        "Please ask the club office for help."
    ),
    "junior.profile.not_linked_note": "No private information is shown until your profile is linked safely.",
    "junior.field.full_name": "Full name",
    "junior.field.membership_id": "Membership ID",
    "junior.field.category": "Membership category",
    "junior.field.status": "Status",
    "junior.field.age_group": "Age group",
    "junior.field.joined_on": "Joined on",
    "junior.field.phone": "Phone",
    "junior.guardian.title": "My Children",
    "junior.guardian.lead": "Welcome, {name}. These are the children linked to your guardian account.",
    "junior.guardian.children_title": "Linked children",
    "junior.guardian.no_children": (
        "No children are linked to your account yet. "
        "Please contact the club office if this is not right."
    ),
    "junior.guardian.note": (
        "You can only see the children linked to you. This page is read-only; "
        "contact club staff for any change."
    ),
    "junior.guardian.not_linked": (
        "Your guardian profile is not linked to this login yet. "
        "Please ask the club office for help."
    ),
    "junior.guardian.not_linked_note": "No children are shown until your guardian profile is linked safely.",
    "junior.child.back": "Back to my children",
    "junior.child.eyebrow": "SPSC Junior · My Child",
    "junior.child.lead": "This is the profile of your linked child. It is read-only.",
    "junior.child.guardians_title": "Parents and guardians",
    "junior.child.emergency_title": "Emergency contacts",
    "junior.child.consents_title": "Consent decisions",
    "junior.child.consents_lead": (
        "These consent decisions were recorded by club staff. "
        "Contact the club office to update them."
    ),
    "junior.child.note": (
        "You can only see children linked to your guardian account. "
        "For any change, please contact club staff."
    ),
    "junior.staff.title": "Member profiles are managed in SPSC Management",
    "junior.staff.message": (
        "You are signed in with a staff role. Member and guardian private profiles "
        "are opened from the Members module in SPSC Management."
    ),
    "junior.staff.note": "Private member data is never shown in SPSC Junior to staff accounts.",
    "junior.staff.open": "Open SPSC Management",
    # SPSC Management shell -------------------------------------------------
    "mgmt.base.suite": "Management Suite",
    "mgmt.base.nav_label": "Management navigation",
    "mgmt.base.sections_label": "Management sections",
    "mgmt.base.close_menu": "Close menu",
    "mgmt.base.open_nav": "Open navigation",
    "mgmt.base.footer_note": "Private club records · role-based access",
    "mgmt.base.eyebrow": "SPSC Management",
    "mgmt.dashboard.title": "Dashboard | SPSC Management",
    "mgmt.dashboard.kicker": "Command centre",
    "mgmt.dashboard.heading": "Welcome to SPSC Management",
    "mgmt.dashboard.lead": (
        "This management shell brings the club's modules together. Live records "
        "appear here as each module is built and permission-checked."
    ),
    "mgmt.dashboard.pill": "Phase 4 live",
    "mgmt.stats.aria": "Club summary",
    "mgmt.stats.active_members": "Active members",
    "mgmt.stats.active_note_live": "Live from member records",
    "mgmt.stats.active_note_restricted": "Restricted to Members roles",
    "mgmt.stats.teams": "Teams",
    "mgmt.stats.teams_note": "Arrives in Phase 5",
    "mgmt.stats.events": "Upcoming events",
    "mgmt.stats.events_note": "Arrives with activity modules",
    "mgmt.stats.finance": "Finance summary",
    "mgmt.stats.finance_note": "Arrives in Phase 10",
    "mgmt.modules.title": "Club modules",
    "mgmt.modules.lead": "Every area has its own permissions, validation and audit trail.",
    "mgmt.card.open": "Open module",
    "mgmt.privacy.title": "Private by design",
    "mgmt.privacy.body": (
        "Children's documents, contact details and guardian information are only "
        "visible to authorised roles. Every sensitive access is recorded in the audit log."
    ),
    "mgmt.nav.dashboard": "Dashboard",
    "mgmt.nav.members": "Members",
    "mgmt.nav.sports": "Sports",
    "mgmt.nav.cultural": "Cultural",
    "mgmt.nav.community": "Community",
    "mgmt.nav.events": "Events",
    "mgmt.nav.attendance": "Attendance",
    "mgmt.nav.finance": "Finance",
    "mgmt.nav.reports": "Reports",
    "mgmt.nav.settings": "Settings",
    "mgmt.group.overview": "Overview",
    "mgmt.group.club": "Club",
    "mgmt.group.administration": "Administration",
    "mgmt.phase.dashboard": "Phase 2",
    "mgmt.phase.members": "Phase 4",
    "mgmt.phase.sports": "Phase 5",
    "mgmt.phase.cultural": "Phases 6–7",
    "mgmt.phase.community": "Phase 8",
    "mgmt.phase.events": "Phases 5–7",
    "mgmt.phase.attendance": "Phases 5–7",
    "mgmt.phase.finance": "Phase 10",
    "mgmt.phase.reports": "Phase 11",
    "mgmt.phase.settings": "Phase 3",
    "mgmt.section.members.description": "Member registration, unique membership IDs, guardians and private documents.",
    "mgmt.section.sports.description": "Sports, teams, age groups, training schedules, matches and player progress.",
    "mgmt.section.sports.empty_title": "Sports management arrives in Phase 5",
    "mgmt.section.sports.message": (
        "Cricket, football, badminton, swimming, athletics and volleyball "
        "will be configured here with their own rules and records."
    ),
    "mgmt.section.cultural.description": "Creative projects and cultural activities, competitions and portfolios.",
    "mgmt.section.cultural.empty_title": "Creativity and culture arrive in Phases 6–7",
    "mgmt.section.cultural.message": (
        "Drawing, music, dance, writing, photography and cultural events "
        "will be organised here with moderated galleries."
    ),
    "mgmt.section.community.description": "Announcements, volunteers, community projects and moderated feedback.",
    "mgmt.section.community.empty_title": "Community tools arrive in Phase 8",
    "mgmt.section.community.message": (
        "Approved announcements, volunteer opportunities and suggestions "
        "will be managed here."
    ),
    "mgmt.section.events.description": "Club events, activities and schedules in one shared calendar.",
    "mgmt.section.events.empty_title": "Event planning arrives with the activity modules",
    "mgmt.section.events.message": (
        "Training sessions, workshops, matches and cultural programmes "
        "will share a single events calendar."
    ),
    "mgmt.section.attendance.description": "Quick attendance records for sessions, events and activities.",
    "mgmt.section.attendance.empty_title": "Attendance tracking arrives with the activity modules",
    "mgmt.section.attendance.message": (
        "Coaches and instructors will be able to record attendance for "
        "their sessions and keep guardians informed."
    ),
    "mgmt.section.finance.description": "Membership fees, donations, expenses, budgets and double-entry accounts.",
    "mgmt.section.finance.empty_title": "Finance and accounting arrive in Phase 10",
    "mgmt.section.finance.message": (
        "Treasurer-approved transactions, receipts and financial reports "
        "will be managed here with a full audit trail."
    ),
    "mgmt.section.reports.description": "Club reports, analytics and exportable summaries.",
    "mgmt.section.reports.empty_title": "Reports arrive after the core modules",
    "mgmt.section.reports.message": (
        "Participation, attendance and financial summaries will be built "
        "from real club records once the modules are live."
    ),
    "mgmt.section.settings.description": "Club profile, roles, permissions and organisational preferences.",
    "mgmt.section.settings.empty_title": "Settings expand with authentication in Phase 3",
    "mgmt.section.settings.message": (
        "User roles, permissions and club configuration will be managed "
        "here by authorised administrators."
    ),
    # Choice labels ---------------------------------------------------------
    "choice.role.super_admin": "Super Administrator",
    "choice.role.president": "President",
    "choice.role.general_secretary": "General Secretary",
    "choice.role.treasurer": "Treasurer",
    "choice.role.sports_secretary": "Sports Secretary",
    "choice.role.cultural_secretary": "Cultural Secretary",
    "choice.role.coach": "Coach",
    "choice.role.member": "Member",
    "choice.role.parent_guardian": "Parent / Guardian",
    "choice.status.pending": "Pending",
    "choice.status.active": "Active",
    "choice.status.suspended": "Suspended",
    "choice.status.inactive": "Inactive",
    "choice.membership_category.junior": "Junior",
    "choice.membership_category.adult": "Adult",
    "choice.membership_category.honorary": "Honorary",
    "choice.age_group.child": "Child",
    "choice.age_group.teen": "Teen",
    "choice.age_group.youth": "Youth",
    "choice.age_group.adult": "Adult",
    "choice.gender.female": "Female",
    "choice.gender.male": "Male",
    "choice.gender.other": "Other",
    "choice.gender.prefer_not_to_say": "Prefer not to say",
    "choice.relationship.father": "Father",
    "choice.relationship.mother": "Mother",
    "choice.relationship.legal_guardian": "Legal guardian",
    "choice.relationship.other": "Other",
    "choice.consent_scope.membership": "Membership administration",
    "choice.consent_scope.general_activities": "Regular club activities",
    "choice.consent_scope.emergency_medical": "Emergency medical care",
    "choice.consent_scope.internal_photo": "Internal photos and records",
    "choice.consent_scope.public_media": "Public website and social media",
    "choice.consent_decision.granted": "Granted",
    "choice.consent_decision.declined": "Declined",
    "choice.consent_decision.withdrawn": "Withdrawn",
    "choice.consent_method.paper_form": "Signed paper form",
    "choice.consent_method.in_person": "Recorded in person",
    "choice.consent_method.guardian_portal": "Guardian portal",
    "choice.consent_method.other": "Other",
    "choice.document_type.birth_registration": "Birth registration",
    "choice.document_type.identity_verification": "Identity verification",
    "choice.document_type.membership_application": "Membership application",
    "choice.document_type.guardian_consent": "Guardian consent",
    "choice.document_type.photograph": "Profile photograph",
    "choice.document_type.other": "Other approved document",
    "choice.audit_action.created": "Member created",
    "choice.audit_action.profile_updated": "Profile updated",
    "choice.audit_action.status_changed": "Status changed",
    "choice.audit_action.guardian_linked": "Guardian linked",
    "choice.audit_action.guardian_updated": "Guardian updated",
    "choice.audit_action.guardian_unlinked": "Guardian unlinked",
    "choice.audit_action.emergency_contact_added": "Emergency contact added",
    "choice.audit_action.emergency_contact_removed": "Emergency contact removed",
    "choice.audit_action.consent_recorded": "Consent recorded",
    "choice.audit_action.document_uploaded": "Document uploaded",
    "choice.audit_action.document_downloaded": "Document downloaded",
    "choice.audit_action.document_verified": "Document verified",
    "choice.audit_action.document_deleted": "Document deleted",
    # Members directory -----------------------------------------------------
    "members.list.title": "Members",
    "members.list.kicker": "Member Management",
    "members.list.heading": "Member directory",
    "members.list.lead": (
        "Search club members, check membership status and open a profile. "
        "Only the details your role allows are shown."
    ),
    "members.list.add": "Add member",
    "members.list.pagination": "Member list pages",
    "members.list.prev": "Previous",
    "members.list.next": "Next",
    "members.list.page_of": "Page {page} of {total}",
    "members.list.result_count": "{count} member(s) found",
    "members.list.empty_title": "No members yet",
    "members.list.empty_body": (
        "Add the first member record to issue a membership ID and begin "
        "guardian and consent tracking."
    ),
    "members.list.empty_filtered_title": "No members match these filters",
    "members.list.empty_filtered_body": "Try a different search term or clear the filters.",
    "members.stats.aria": "Member summary",
    "members.stats.total": "Total members",
    "members.stats.active": "Active members",
    "members.stats.pending": "Pending activation",
    "members.stats.minors": "Minors (under 18)",
    "members.filters.search": "Search",
    "members.filters.search_ph": "Name, Bengali name or membership ID",
    "members.filters.status": "Status",
    "members.filters.category": "Category",
    "members.filters.age_group": "Age group",
    "members.filters.all": "All",
    "members.filters.apply": "Filter",
    "members.filters.clear": "Clear",
    "members.column.member": "Member",
    "members.column.category": "Category",
    "members.column.age_group": "Age group",
    "members.column.status": "Status",
    "members.column.joined": "Joined",
    "members.column.actions": "Actions",
    "members.badge.minor": "Minor",
    # Members profile -------------------------------------------------------
    "members.detail.kicker": "Member profile",
    "members.detail.edit": "Edit profile",
    "members.detail.change_status": "Change status",
    "members.detail.membership": "Membership",
    "members.detail.personal": "Personal and contact details",
    "members.detail.notes": "Internal notes",
    "members.detail.guardians": "Parents and guardians",
    "members.detail.emergency": "Emergency contacts",
    "members.detail.consents": "Guardian consent",
    "members.detail.documents": "Private documents",
    "members.detail.recent_activity": "Recent activity",
    "members.detail.full_audit": "Full audit log",
    "members.detail.back_to_list": "Back to member directory",
    "members.detail.back_to_profile": "Back to profile",
    "members.field.membership_id": "Membership ID",
    "members.field.category": "Membership category",
    "members.field.status": "Status",
    "members.field.joined_on": "Joined on",
    "members.field.age_group": "Age group",
    "members.field.age_years": "age {age}",
    "members.field.date_of_birth": "Date of birth",
    "members.field.phone": "Phone",
    "members.field.address": "Address",
    "members.field.gender": "Gender",
    "members.field.blood_group": "Blood group",
    "members.field.login_account": "Linked login account",
    "members.notes.empty": "No internal notes recorded.",
    # Members form ----------------------------------------------------------
    "members.form.create_title": "Add member",
    "members.form.create_lead": (
        "Create a new member record. It starts as Pending and receives a unique "
        "membership ID when saved."
    ),
    "members.form.create_submit": "Create member",
    "members.form.edit_title": "Edit {name}",
    "members.form.edit_lead": (
        "Update profile details. Membership status is changed only through the "
        "status workflow."
    ),
    "members.form.edit_submit": "Save changes",
    "members.form.full_name": "Full name",
    "members.form.name_bn": "Name in Bengali",
    "members.form.date_of_birth": "Date of birth",
    "members.form.membership_category": "Membership category",
    "members.form.joined_on": "Joining date",
    "members.form.phone": "Phone",
    "members.form.address": "Address",
    "members.form.gender": "Gender",
    "members.form.blood_group": "Blood group",
    "members.form.internal_notes": "Internal notes",
    "members.form.user": "Linked login account",
    "members.form.name_bn_help": "Optional. Used on bilingual records and ID cards.",
    "members.form.date_of_birth_help": (
        "Used to work out age group and safeguarding rules. Members under 18 are minors."
    ),
    "members.form.joined_on_help": (
        "Required before a membership can become Active. Also sets the year in the membership ID."
    ),
    "members.form.phone_help": "7 to 20 digits. Spaces, dashes and a leading + are allowed.",
    "members.form.internal_notes_help": (
        "Visible only to roles with notes permission. Never record sensitive documents here."
    ),
    "members.form.user_help": (
        "Optional. Only Member-role logins not linked to another profile are listed."
    ),
    "members.form.full_name_ph": "e.g. Ayesha Rahman",
    "members.form.name_bn_ph": "নাম বাংলায়",
    "members.form.phone_ph": "e.g. +880 1712 345678",
    "members.form.address_ph": "Village, union, upazila, district",
    "members.error.invalid_phone": (
        "Enter a valid phone number (7 to 20 digits; +, spaces and dashes allowed)."
    ),
    "members.error.dob_future": "Date of birth cannot be in the future.",
    "members.error.joined_future": "Joining date cannot be in the future.",
    "members.error.adult_age": (
        "Adult members must be 18 years or older. Use Junior for a member under 18."
    ),
    "members.error.user_role": "Only accounts with the Member role can be linked to a member profile.",
    "members.error.guardian_user_role": (
        "Only accounts with the Parent / Guardian role can be linked to a guardian."
    ),
    "members.error.required": "This field is required.",
    "members.error.file_required": "Choose a private document to upload.",
    "members.error.file_type": "Only PDF, JPG, PNG or WEBP documents are allowed.",
    "members.error.file_size": "Documents must be 5 MB or smaller.",
    "members.error.file_content": "The file contents do not match its file type.",
    "members.error.file_unreadable": "The file could not be read. Please try again.",
    # Flash messages --------------------------------------------------------
    "members.message.created": "Member {name} created with membership ID {membership_id}.",
    "members.message.updated": "Member profile updated.",
    "members.message.status_changed": "Membership status changed to {status}.",
    "members.message.guardian_linked": "Guardian linked to this member.",
    "members.message.guardian_updated": "Guardian details updated.",
    "members.message.guardian_unlinked": "Guardian unlinked from this member.",
    "members.message.emergency_added": "Emergency contact added.",
    "members.message.emergency_removed": "Emergency contact removed.",
    "members.message.consent_recorded": "Consent decision recorded.",
    "members.message.document_uploaded": "Private document uploaded.",
    "members.message.document_verified": "Document marked as verified.",
    "members.message.document_deleted": "Private document deleted.",
    # Status workflow -------------------------------------------------------
    "members.status.title": "Change membership status",
    "members.status.lead": (
        "Choose the next status for {name}. Status changes follow the club's fixed "
        "workflow and are recorded in the audit log."
    ),
    "members.status.submit": "Update status",
    "members.status.new_status": "New status",
    "members.status.reason": "Reason",
    "members.status.reason_help": (
        "Optional. Stored in the audit log (for example: documents not yet complete)."
    ),
    "members.status.joined_on_help": (
        "Required to activate a membership if no joining date is recorded yet."
    ),
    "members.status.choose": "Choose a status",
    "members.status.error_transition": "This status change is not allowed from the current status.",
    "members.status.blockers_title": "Before this member can become Active",
    "members.status.blockers_hint": (
        "Complete the missing items, then activate the membership. "
        "Requirements are checked again when you save."
    ),
    "members.status.no_transitions": "No further status changes are available for this member.",
    "members.status.blocker.joined_on": "Record a joining date.",
    "members.status.blocker.guardian": (
        "Link at least one parent or guardian (required for minors under 18)."
    ),
    "members.status.blocker.consent": (
        "Record a current GRANTED membership consent from a linked guardian "
        "(required for minors under 18)."
    ),
    "members.status.blocker.emergency": (
        "Add at least one emergency contact (required for minors under 18)."
    ),
    "members.status.blocker.adult_age": "Adult members must be 18 years or older.",
    # Guardians -------------------------------------------------------------
    "members.guardian.add": "Add guardian",
    "members.guardian.add_title": "Add a parent or guardian",
    "members.guardian.add_lead": (
        "Link an existing guardian or create a new guardian record for {name}."
    ),
    "members.guardian.add_submit": "Link guardian",
    "members.guardian.edit_title": "Edit guardian link",
    "members.guardian.edit_lead": (
        "Update {name}'s details and their relationship to {member}."
    ),
    "members.guardian.existing": "Existing guardian",
    "members.guardian.existing_help": (
        "Choose an existing guardian to link, or leave blank and fill in the new "
        "guardian details below."
    ),
    "members.guardian.choose_existing": "Create a new guardian instead",
    "members.guardian.full_name": "Guardian full name",
    "members.guardian.name_bn": "Guardian name in Bengali",
    "members.guardian.phone": "Guardian phone",
    "members.guardian.alternate_phone": "Alternate phone",
    "members.guardian.email": "Email address",
    "members.guardian.login_account": "Guardian login account",
    "members.guardian.login_account_help": (
        "Optional. Only Parent / Guardian-role logins not linked to another guardian are listed."
    ),
    "members.guardian.relationship": "Relationship to member",
    "members.guardian.relationship_note": "Relationship note",
    "members.guardian.relationship_note_help": (
        "Required when the relationship is Other (for example: uncle, elder sister)."
    ),
    "members.guardian.is_primary": "Primary guardian",
    "members.guardian.is_primary_help": (
        "The primary guardian is shown first. Only one guardian per member can be primary."
    ),
    "members.guardian.primary": "Primary",
    "members.guardian.empty": (
        "No guardians linked yet. Minors need at least one linked guardian before activation."
    ),
    "members.guardian.unlink": "Unlink",
    "members.guardian.error_choose_one": (
        "Choose an existing guardian or enter new guardian details, not both."
    ),
    "members.guardian.error_new_name": (
        "Enter the new guardian's full name, or choose an existing guardian."
    ),
    "members.guardian.error_new_phone": (
        "Enter the new guardian's phone number, or choose an existing guardian."
    ),
    "members.guardian.error_note_required": "Please describe the relationship when you choose Other.",
    # Emergency contacts ----------------------------------------------------
    "members.emergency.add": "Add emergency contact",
    "members.emergency.add_title": "Add emergency contact",
    "members.emergency.add_lead": (
        "Add a person the club can contact in an emergency for {name}."
    ),
    "members.emergency.add_submit": "Add contact",
    "members.emergency.name": "Contact name",
    "members.emergency.relationship": "Relationship",
    "members.emergency.phone": "Phone",
    "members.emergency.alternate_phone": "Alternate phone",
    "members.emergency.is_primary": "Primary emergency contact",
    "members.emergency.is_primary_help": (
        "The primary contact is called first. Only one contact per member can be primary."
    ),
    "members.emergency.primary": "Primary",
    "members.emergency.empty": (
        "No emergency contacts recorded yet. Minors need at least one before activation."
    ),
    "members.emergency.name_ph": "e.g. Rahim Uddin",
    "members.emergency.relationship_ph": "e.g. Uncle, Neighbour, Family friend",
    # Consent ---------------------------------------------------------------
    "members.consent.add": "Record consent",
    "members.consent.add_title": "Record guardian consent",
    "members.consent.add_lead": (
        "Record a new consent decision for {name}. The previous current decision "
        "for the same scope is kept in history."
    ),
    "members.consent.add_submit": "Save consent decision",
    "members.consent.guardian": "Guardian",
    "members.consent.choose_guardian": "Choose a linked guardian",
    "members.consent.scope": "Consent scope",
    "members.consent.decision": "Decision",
    "members.consent.policy_version": "Policy version",
    "members.consent.policy_version_help": (
        "Version of the consent wording shown to the guardian (for example: v1)."
    ),
    "members.consent.method": "How consent was recorded",
    "members.consent.note": "Note",
    "members.consent.note_help": (
        "Optional internal note (for example: signed form kept in office file). "
        "Do not include sensitive details."
    ),
    "members.consent.hint": (
        "The latest decision per scope is current. For minors, an active membership "
        "needs a current GRANTED membership consent from a linked guardian."
    ),
    "members.consent.history": "Show consent history",
    "members.consent.history_date": "Recorded on",
    "members.consent.current": "Current",
    "members.consent.error_unlinked": (
        "Consent can only be recorded from a guardian linked to this member."
    ),
    # Documents -------------------------------------------------------------
    "members.document.document_type": "Document type",
    "members.document.label": "Short label",
    "members.document.label_help": (
        "Optional. Shown only to authorised staff in the private member record."
    ),
    "members.document.file": "Private file",
    "members.document.file_help": (
        "PDF, JPG, PNG or WEBP. Maximum 5 MB. Files are stored privately and are "
        "never served from a public URL."
    ),
    "members.document.verification_note": "Verification note",
    "members.document.verification_note_help": (
        "Optional short note recorded when a document is marked as verified."
    ),
    "members.documents.upload": "Upload document",
    "members.documents.upload_title": "Upload private document",
    "members.documents.upload_lead": (
        "Upload a private document for {name}. Only authorised Member Management "
        "roles can download it."
    ),
    "members.documents.upload_submit": "Upload private document",
    "members.documents.download": "Download",
    "members.documents.verify": "Verify",
    "members.documents.delete": "Delete",
    "members.documents.verified_badge": "Verified",
    "members.documents.unverified_badge": "Not verified",
    "members.documents.verified_by": "Verified by",
    "members.documents.verify_note_ph": "Optional verification note",
    "members.documents.empty": "No private documents uploaded.",
    "members.documents.hint": (
        "Private files are stored outside public folders. Every download is "
        "permission-checked and recorded in the audit log."
    ),
    # Audit trail -----------------------------------------------------------
    "members.audit.title": "Audit log",
    "members.audit.heading": "Member audit log",
    "members.audit.kicker": "Activity history",
    "members.audit.lead": "Append-only history of changes and document access for {name}.",
    "members.audit.append_only_title": "Append-only record",
    "members.audit.append_only_body": (
        "Audit entries cannot be edited or deleted in the app. Metadata records only "
        "non-sensitive references such as IDs, field names and status keys."
    ),
    "members.audit.column.date": "When",
    "members.audit.column.action": "Action",
    "members.audit.column.actor": "By",
    "members.audit.column.details": "Details",
    "members.audit.empty": "No audit events recorded yet.",
}
