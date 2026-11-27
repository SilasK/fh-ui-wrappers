"""Static serving must stay inside its root."""

from fasthtml.common import fast_app
from starlette.testclient import TestClient

from fh_ui_wrappers import confine_path, register_static_route


def make(tmp_path):
    root = tmp_path / "static"
    root.mkdir()
    (root / "ok.txt").write_text("ok")
    (tmp_path / "secret.yaml").write_text("secret")
    (root / "link.yaml").symlink_to(tmp_path / "secret.yaml")
    app, _ = fast_app()
    register_static_route(app, root, prefix="/static", cache_control="public, max-age=60")
    return root, TestClient(app)


def test_serves_inside_root(tmp_path):
    _, client = make(tmp_path)
    r = client.get("/static/ok.txt")
    assert r.status_code == 200 and r.text == "ok"
    assert r.headers["cache-control"] == "public, max-age=60"


def test_rejects_escapes(tmp_path):
    _, client = make(tmp_path)
    for url in ("/static/../secret.yaml", "/static/..%2fsecret.yaml", "/static/%2e%2e/secret.yaml",
                "/static/link.yaml", "/static/ok.txt%00.yaml"):
        assert client.get(url).status_code in (404, 400), url
        assert "secret" not in client.get(url).text, url


def test_confine_path(tmp_path):
    root, _ = make(tmp_path)
    assert confine_path(root, "ok.txt") is not None
    assert confine_path(root, "../secret.yaml") is None
    assert confine_path(root, "missing.txt") is None
