# fh-ui-wrappers

Reusable [FastHTML](https://www.fastht.ml/) + [MonsterUI](https://monsterui.answer.ai/)
UI wrappers, extracted from the PartageRiviera app and generalised for reuse.

Everything here is intentionally small and copy-paste friendly: one module per
family of controls, no framework, no build step. Edit the files directly — this
is a reference library, not a released package.

## What is in the box

| Module | Helpers |
| --- | --- |
| `buttons.py` | `Button`, `IconButton`, `LinkButton`, `NavLink` |
| `forms.py` | `Label`, `Dropdown`, `Checkbox`, `CheckboxRow`, `Radio`, `RadioRow`, `form_controls_style` |
| `overlays.py` | `Modal`, `ModalTrigger`, `photo_thumb`, `photo_overlay_script` |
| `static_files.py` | `register_static_route`, `confine_path`: static serving that cannot escape its directory |
| `debug_overlay.py` | in-page "BUG" reporter: client assets + issue bundle writer |

## Install

```bash
git clone https://github.com/SilasK/fh-ui-wrappers
cd fh-ui-wrappers
pip install -e .
```

Dependencies: `python-fasthtml`, `monsterui`, `pyyaml`.

## Quick start

```python
from fasthtml.common import *
from monsterui.all import Theme, ThemeRadii, ThemeShadows
from fh_ui_wrappers import (
    Button, IconButton, Dropdown, Checkbox, CheckboxRow,
    Modal, ModalTrigger, ModalCloseButton,
    photo_thumb, photo_overlay_script,
)

hdrs = (
    *Theme.blue.headers(radii=ThemeRadii.lg, shadows=ThemeShadows.lg),
    Script(src="https://cdn.jsdelivr.net/npm/franken-ui@2.0.0/dist/js/icon.iife.js",
           type="module"),
    photo_overlay_script(),
)

app, rt = fast_app(hdrs=hdrs, pico=False)

@rt("/")
def get():
    return Titled(
        "Example",
        Button("Enregistrer", submit=True),
        IconButton("trash", label="Supprimer", variant="danger"),
        Dropdown({"a": "Groupe A", "b": "Groupe B"}, name="group",
                 placeholder="Choisir…"),
        Checkbox(name="paid", label="Payé"),
    )

serve()
```

Run the full demo:

```bash
python examples/demo.py
```

## Buttons

`Button` wraps `cls="uk-btn uk-btn-*"` and the icon + label pattern.

```python
Button("Enregistrer", submit=True)
Button("Supprimer", variant="danger", hx_post="/delete")
Button("Planifier", icon="calendar", **{"uk-toggle": "target: #plan-modal"})
Button("Petit", size="sm", variant="secondary")
```

Variants: `primary`, `secondary`, `danger`, `destructive`, `ghost`,
`default`, `text`, `link`, `icon`. Sizes: `xs`, `sm`, `lg`, `xl`.

`Button` defaults to `type="button"` so action buttons never submit a form by
accident. Pass `submit=True` for real submit buttons.

```python
IconButton("camera", label="Prendre une photo")
IconButton("plus", text="Ajouter", variant="primary", size="sm")
LinkButton("Retour", href="/admin", icon="arrow-left", variant="ghost")
NavLink("Tableau de bord", "/admin", active=True, icon="home")
```

`IconButton` sets `aria-label` and `title` from `label`, so icon-only buttons
stay accessible.

## Dropdowns

`Dropdown` accepts a dict, `[(value, label), ...]`, a list of strings, or
objects:

```python
# Labelled: returns MonsterUI's LabelSelect (FormLabel + Select)
Dropdown({"a": "Groupe A", "b": "Groupe B"}, name="group", label="Groupe",
         value="a")

Dropdown(groups, name="group_id", label="Groupe", value_attr="group_id",
         label_attr="name", placeholder="Choisir un groupe…")

# Bare select, no label
Dropdown(options, name="filter")

# Plain native <select> (reliable form submission)
Dropdown(options, name="date", label="Date", native=True, cls="uk-select w-44")
```

When `label` is given the wrapper uses MonsterUI's **`LabelSelect`**, which
pairs a `FormLabel` (`uk-form-label`, not the pill-shaped `uk-label`) with the
styled select and links them via `for`/`id` (the id defaults to `name`).
Without `label` you get the bare `Select`, so you can place your own label.

Two MonsterUI gotchas are handled for you:

1. **`hx-trigger` must be passed as `hx_trigger`.** MonsterUI rewrites the
   underscore kwarg to `uk-select:input from:#id`; a literal `hx-trigger` string
   bypasses the bridge and silently degrades to `delay` with no event. The
   wrapper translates it.
2. **Sometimes a native `<select>` is safer.** MonsterUI's `Select` renders a
   JS custom element that carries `name` on the wrapper; use `native=True` for
   forms where the selected value must be submitted reliably. `multiple=True`
   always uses the native element because the bridge does not forward
   `multiple` to the inner control.

## Checkboxes

```python
Checkbox(name="paid", label="Payé", checked=True)

CheckboxRow(
    "group_ids", group.group_id, group.name,
    description=f"— {headcount} bénéficiaires",
    checked=eligible,
    disabled=not eligible,
    extra=date_select,
)
```

`CheckboxRow` produces the bold title + muted description + optional right-hand
slot layout used in the "Planifier maintenant" modal.

`include_hidden=True` adds a hidden empty field so an unchecked single boolean
still submits `name=""`. Do not use it for repeated checkbox names.

## Overlays

### Photo viewer

```python
# once, in fast_app(hdrs=...)
photo_overlay_script()

# anywhere
photo_thumb("/photos/portrait.jpg", alt="Portrait")
```

Click opens a full-screen viewer; wheel zooms, Escape or a click on the
backdrop closes it.

### Modal

```python
ModalTrigger("Planifier maintenant", target="plan-modal", icon="calendar")

Modal(
    Form(...),
    title="Planifier les distributions",
    modal_id="plan-modal",
    footer=ModalCloseButton("Annuler"),
)
```

### Debug overlay (issue reporter)

A "BUG" tab on the right edge opens a panel that captures a screenshot, the
DOM, the browser console and the recent server log into
`debug/issues/<timestamp>-<slug>/`.

```python
from fh_ui_wrappers import debug_overlay_script

hdrs = (..., debug_overlay_script())
```

The script injects its own styles, so one `Script` is enough; `DEBUG_OVERLAY_STYLE`
is still exported for apps that ship the CSS separately.

Register the two endpoints (see `examples/debug_routes.py`):

```python
from examples.debug_routes import register_debug_overlay
register_debug_overlay(rt, base_dir=Path("debug/issues"), log_dir=Path("logs"),
                       is_admin=lambda session: bool(session.get("admin")))
```

`DEBUG_OVERLAY=0` disables the tab; `DEBUG_OVERLAY=all` offers it to every
visitor (dev only). Without `is_admin` every visitor can submit.

The bundle records who reported it: pass the session through
`session_reporter` and every `issue.md` front matter gets a `reporter` block
with `role` plus the account (`user_id`, `email`, `org_slug`) or, for readers,
the event (`session_slug`, `session_id`, `reader_id`). The example routes wire
this up; anonymous sessions store an empty block.

Submissions are publicly reachable on a dev deployment, so the bundle writer
bounds them: 10k characters of description, 5 MB DOM, 2 MB console log and
25 MB screenshot. The client retries a failed screenshot with a neutral palette
because html2canvas 1.4.1 crashes on `oklch()` / `color-mix()` design tokens.

## Design notes

- **Plain labels.** MonsterUI's `Label` renders a `uk-label` badge. `Label` here
  renders a plain `<label>` so form labels are not coloured pills.
- **`uk-btn` classes, not MonsterUI's `Button`.** MonsterUI's `Button` adds
  `uk-btn` itself but forces a default variant; the wrappers give you an
  explicit variant and a safe default `type`.
- **Copy, don't import, if you prefer.** The modules have no internal magic.
  Copy the function you need into your project and delete the rest.

## Extracted from

PartageRivieraDB (`utils/ui_components.py`, `utils/layout.py`,
`utils/debug_overlay.py` and the admin route modules). The patterns were kept
behaviourally identical; names and docstrings were cleaned up for reuse.

## License

MIT — see [LICENSE](LICENSE).


## Safe static files

`fast_app(static_path="dir")` does not confine requests to `dir`: FastHTML builds
`FileResponse(f"{static_path}/{fname}.{ext}")` directly, so
`/..%2fconfig.yaml` returns a file outside the folder (found on a live blog,
where it also returned a token file under `~/.config`). Use this instead:

```python
from fh_ui_wrappers import register_static_route

app, rt = fast_app()   # static_path=None does NOT disable the default route
register_static_route(app, "static", prefix="/static")
# register before catch-all routes like "/{slug:path}"
```

`register_static_route` also removes the unconfined route `fast_app()` adds (it serves from the
working directory even with `static_path=None`). `confine_path(root, fname)` resolves the path and returns it only if it is an
existing file below `root`. Symlinks that point outside are rejected too.

## Dropdown chevron and radios

Add `form_controls_style()` once to the page headers. It draws the dropdown
chevron (MonsterUI's `uk-select` shows none in some builds) and styles `Radio`
with vector borders, so it stays crisp at any pixel density:

```python
from fh_ui_wrappers import Radio, RadioRow, form_controls_style

hdrs = (*theme_headers, form_controls_style())
Radio(name="mode", value="auto", label="Automatic", checked=True)
RadioRow("mode", "manual", "Manual", description="Approve each request")
```
