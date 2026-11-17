"""Safe static file serving for FastHTML apps.

``fast_app()`` registers a default ``/{fname:path}.{ext:static}`` route that
serves files from the working directory (usually the repository root) for ~70
extensions and follows ``..`` segments. Anything readable by the service user
with a known extension (``.env``, ``.db``, ``.py``, ``.yaml``...) can leak.

``serve_static_safely`` removes that route and mounts one handler that only
serves files resolving inside a single directory::

    app, rt = fast_app(...)
    serve_static_safely(app, "static")
"""

from pathlib import Path

from starlette.responses import FileResponse, Response

#: Path pattern of the catch-all route that ``fast_app()`` always registers.
DEFAULT_STATIC_ROUTE = "/{fname:path}.{ext:static}"


def remove_default_static_route(app) -> int:
    """Drop FastHTML's catch-all static route. Returns how many were removed."""
    before = len(app.router.routes)
    app.router.routes[:] = [
        r for r in app.router.routes if getattr(r, "path", None) != DEFAULT_STATIC_ROUTE
    ]
    return before - len(app.router.routes)


def serve_static_safely(app, directory="static", url_prefix="/static", **response_kwargs):
    """Serve ``directory`` under ``url_prefix`` and nothing else.

    The requested path is resolved (so plain and percent-encoded ``..`` and
    symlinks are followed) and must stay inside ``directory``; otherwise 404.
    Extra ``response_kwargs`` (e.g. ``headers``) go to ``FileResponse``.
    """
    remove_default_static_route(app)
    root = Path(directory).resolve()

    @app.get(f"{url_prefix.rstrip('/')}/{{fname:path}}")
    def _static(fname: str):
        target = (root / fname).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            return Response(status_code=404)
        return FileResponse(target, **response_kwargs)

    return _static
