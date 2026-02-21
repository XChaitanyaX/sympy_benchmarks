"""Pytest-codspeed benchmark file.

This module wraps the ASV (airspeed velocity) benchmark classes as
pytest-codspeed benchmarks. Each ASV class with ``time_*`` methods is
parameterized and executed through the ``benchmark`` fixture provided by
pytest-codspeed.
"""

import inspect

import pytest

from benchmarks.conftest import _ALL_BENCHMARKS


@pytest.mark.benchmark
@pytest.mark.parametrize(
    "bench_cls, method_name, param_combo",
    [(cls, method, combo) for cls, method, combo, _ in _ALL_BENCHMARKS],
    ids=[tid for _, _, _, tid in _ALL_BENCHMARKS],
)
def test_asv_benchmark(benchmark, bench_cls, method_name, param_combo):
    """Run a single ASV time_* method through pytest-codspeed."""
    instance = bench_cls.__new__(bench_cls)

    # Run setup if present
    if hasattr(instance, "setup"):
        try:
            sig = inspect.signature(instance.setup)
            nparams = len(sig.parameters)
        except (ValueError, TypeError):
            nparams = 0
        try:
            if nparams > 0 and param_combo:
                instance.setup(*param_combo)
            else:
                instance.setup()
        except NotImplementedError:
            pytest.skip("Benchmark skipped via NotImplementedError in setup")

    # Get the method to benchmark
    method = getattr(instance, method_name)

    # Determine if method takes params
    try:
        sig = inspect.signature(method)
        method_nparams = len(sig.parameters)
    except (ValueError, TypeError):
        method_nparams = 0

    # Run the benchmark
    if method_nparams > 0 and param_combo:
        benchmark(lambda: method(*param_combo))
    else:
        benchmark(method)
