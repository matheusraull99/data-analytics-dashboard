"""Smoke test: garante que o app Streamlit importa sem erro."""

from __future__ import annotations

import importlib


def test_app_module_imports() -> None:
    module = importlib.import_module("analytics.app")
    assert hasattr(module, "render")
    assert hasattr(module, "load_data")
