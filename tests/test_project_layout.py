
"""Project structure and local security checks."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_auth_assets_are_separate_and_present():
    from invoiceflow.ui import __doc__

    for name in (
        "auth.html",
        "auth.css",
        "auth.js",
        "cloud_workspace.css",
    ):
        path = ROOT / "invoiceflow" / "ui" / "assets" / name
        assert path.is_file()
        assert path.stat().st_size > 50


def test_cloud_backend_layers_are_present():
    for name in (
        "contacts",
        "finance",
        "saved_adapter",
        "payments_adapter",
        "dashboard_adapter",
        "financial_insights",
        "dashboard_view",
        "invoice_details",
    ):
        path = ROOT / "invoiceflow" / "cloud" / f"{name}.py"
        assert path.is_file()


def test_original_and_cloud_pages_are_kept():
    for name in (
        "dashboard",
        "invoices",
        "saved_invoices",
        "payments",
        "contacts",
    ):
        assert (ROOT / "pages" / f"{name}.py").is_file()
        assert (ROOT / "pages" / f"cloud_{name}.py").is_file()

    assert (ROOT / "legacy_app.py").is_file()
    assert (ROOT / "app.py").is_file()


def test_sensitive_local_files_are_gitignored():
    """Development files may exist locally but must be ignored by Git."""

    gitignore = ROOT / ".gitignore"
    assert gitignore.is_file()

    rules = {
        line.strip()
        for line in gitignore.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    required_rules = {
        ".venv/",
        ".streamlit/secrets.toml",
        ".env",
        "data/",
        "*.db",
    }

    assert required_rules.issubset(rules), (
        f"Missing .gitignore rules: {required_rules - rules}"
    )


def test_cloud_navigation_uses_protected_app():
    app = (ROOT / "app_cloud.py").read_text(
        encoding="utf-8"
    )

    assert "prepare_auth()" in app
    assert "st.stop()" in app
    assert "render_workspace_sidebar" in app
    assert "navigation.run()" in app
