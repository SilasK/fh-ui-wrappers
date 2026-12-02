"""Reusable FastHTML + MonsterUI UI wrappers.

Extracted and generalised from the PartageRiviera app. Copy this package into a
project, or add the repository as a dependency, and import the pieces you need::

    from fh_ui_wrappers import Button, IconButton, Dropdown, Checkbox
    from fh_ui_wrappers import Modal, ModalTrigger, photo_thumb, photo_overlay_script
    from fh_ui_wrappers import DEBUG_OVERLAY_STYLE, debug_overlay_script
"""

from .buttons import (
    BUTTON_SIZES,
    BUTTON_VARIANTS,
    Button,
    IconButton,
    LinkButton,
    NavLink,
)
from .debug_overlay import (
    DEBUG_OVERLAY_STYLE,
    create_issue_bundle,
    debug_overlay_enabled,
    debug_overlay_headers,
    debug_overlay_public,
    debug_overlay_script,
    recent_log_tail,
    recent_server_log,
    session_reporter,
)
from .static_files import confine_path, register_static_route, remove_default_static_route
from .forms import (
    FORM_CONTROLS_CSS,
    Checkbox,
    CheckboxRow,
    Dropdown,
    Label,
    Radio,
    RadioRow,
    form_controls_style,
)
from .overlays import (
    PHOTO_OVERLAY_SCRIPT,
    Modal,
    ModalCloseButton,
    ModalTitle,
    ModalTrigger,
    photo_overlay_script,
    photo_thumb,
)

__all__ = [
    "BUTTON_SIZES",
    "BUTTON_VARIANTS",
    "Button",
    "Checkbox",
    "CheckboxRow",
    "DEBUG_OVERLAY_STYLE",
    "Dropdown",
    "FORM_CONTROLS_CSS",
    "IconButton",
    "Label",
    "LinkButton",
    "Modal",
    "ModalCloseButton",
    "ModalTitle",
    "ModalTrigger",
    "NavLink",
    "Radio",
    "RadioRow",
    "PHOTO_OVERLAY_SCRIPT",
    "confine_path",
    "form_controls_style",
    "create_issue_bundle",
    "debug_overlay_enabled",
    "debug_overlay_headers",
    "debug_overlay_public",
    "debug_overlay_script",
    "photo_overlay_script",
    "photo_thumb",
    "recent_log_tail",
    "recent_server_log",
    "remove_default_static_route",
    "register_static_route",
    "session_reporter",
]
