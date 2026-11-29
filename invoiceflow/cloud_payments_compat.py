"""Backward-compatible import path for invoiceflow.cloud.payments_adapter."""
import importlib as _importlib
import sys as _sys
_sys.modules[__name__] = _importlib.import_module("invoiceflow.cloud.payments_adapter")
