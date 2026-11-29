"""Backward-compatible import path for invoiceflow.cloud.dashboard_adapter."""
import importlib as _importlib
import sys as _sys
_sys.modules[__name__] = _importlib.import_module("invoiceflow.cloud.dashboard_adapter")
