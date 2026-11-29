"""Launch the authenticated InvoiceFlow Pro cloud application."""

from pathlib import Path
import runpy

runpy.run_path(
    str(Path(__file__).with_name("app_cloud.py")),
    run_name="__main__",
)