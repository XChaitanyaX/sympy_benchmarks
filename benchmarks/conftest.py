"""Conftest for pytest-codspeed integration.

This module auto-discovers ASV benchmark classes from the benchmarks package
and generates pytest-compatible benchmark functions using pytest_generate_tests.
"""

import itertools
import importlib
import inspect
import pkgutil

import pytest

import benchmarks


def _discover_asv_benchmarks():
    """Discover all ASV benchmark classes and their time_* methods.

    Returns a list of tuples:
        (class, method_name, param_combo, test_id)
    """
    results = []

    for _importer, modname, _ispkg in pkgutil.walk_packages(
        benchmarks.__path__, prefix=benchmarks.__name__ + "."
    ):
        if "conftest" in modname or "test_" in modname:
            continue
        try:
            mod = importlib.import_module(modname)
        except Exception:
            continue

        for _name, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mod.__name__:
                continue
            # Skip private/base classes that begin with underscore
            if _name.startswith("_"):
                continue
            time_methods = sorted(m for m in dir(cls) if m.startswith("time_"))
            if not time_methods:
                continue

            params = getattr(cls, "params", None)
            if params is not None:
                # Normalize: single list of values -> list of lists
                if isinstance(params, (list, tuple)) and params and not isinstance(
                    params[0], (list, tuple)
                ):
                    params = [params]
                combos = list(itertools.product(*params))
            else:
                combos = [()]

            for method_name in time_methods:
                for combo in combos:
                    if combo:
                        param_str = "-".join(repr(p) for p in combo)
                        test_id = f"{cls.__name__}::{method_name}[{param_str}]"
                    else:
                        test_id = f"{cls.__name__}::{method_name}"

                    results.append((cls, method_name, combo, test_id))

    return results


# Pre-discover all benchmarks at import time
_ALL_BENCHMARKS = _discover_asv_benchmarks()


def pytest_configure(config):
    config.addinivalue_line("markers", "benchmark: mark test as a benchmark")
