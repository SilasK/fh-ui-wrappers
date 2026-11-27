"""Safe static file serving for FastHTML.

`fast_app(static_path="dir")` serves `dir/{fname}.{ext}` with a plain
`FileResponse(f"{static_path}/{fname}.{ext}")` and no containment check. A
request such as `/..%2fconfig.yaml` or `/..%2f..%2f.config%2fgh%2fhosts.yml`
therefore reads any file with a listed extension anywhere on the host.

`fast_app` always registers that route (`static_path=None` does not disable
it, it serves from the working directory), so remove it and register a
confined one with `register_static_route`:

    from fh_ui_wrappers import register_static_route

    app, rt = fast_app()
    register_static_route(app, "static", prefix="/static")   # before catch-all routes
"""

from __future__ import annotations

from pathlib import Path

from starlette.responses import FileResponse, Response


def confine_path(root: str | Path, fname: str) -> Path | None:
    """Return the file `root/fname` if it exists below `root`, else None.

    Resolves symlinks and `..` first, so `../x`, `%2e%2e/x` (already decoded by
    the server) and symlinks pointing outside `root` are all rejected.
    """
    base = Path(root).resolve()
    try:
        path = (base / fname).resolve()
    except (OSError, RuntimeError, ValueError):
        # ValueError: embedded NUL byte from a percent-encoded path.
        return None
    if not path.is_relative_to(base) or not path.is_file():
        return None
    return path


DEFAULT_ROUTE_PATH = "/{fname:path}.{ext:static}"


def remove_default_static_route(app) -> None:
    """Drop the unconfined route that `fast_app()` registers for `static_path`."""
    app.routes[:] = [r for r in app.routes if getattr(r, "path", None) != DEFAULT_ROUTE_PATH]


def register_static_route(
    app,
    root: str | Path,
    prefix: str = "/static",
    cache_control: str | None = None,
) -> None:
    """Serve files below `root` at `{prefix}/{path}`, never outside `root`.

    `prefix=""` serves from the site root (e.g. post assets next to content).
    Register it before any catch-all route such as `/{slug:path}`.
    """
    remove_default_static_route(app)
    prefix = prefix.rstrip("/")

    @app.get(f"{prefix}/{{fname:path}}")
    def _static(fname: str):
        path = confine_path(root, fname)
        if path is None:
            return Response("Not found", status_code=404)
        response = FileResponse(path)
        if cache_control:
            response.headers["Cache-Control"] = cache_control
        return response
