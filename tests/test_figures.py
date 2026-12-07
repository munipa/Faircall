"""Figures render on synthetic data (the look is checked by eye, not here)."""
import pytest

pytest.importorskip("matplotlib")
pytest.importorskip("xgboost")

from analysis.figures import abs_fixes, strike_zone  # noqa: E402
from tests.test_challenge_advisor import _season as _advisor_season  # noqa: E402
from tests.test_bias import _season  # noqa: E402


def test_strike_zone_figure_and_count_areas(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _season(n=30000).to_parquet(raw / "statcast_2025_06.parquet")
    out = strike_zone(2025, raw_dir=raw, reports_dir=tmp_path / "rep")
    assert out["path"].exists() and out["path"].stat().st_size > 10_000
    assert out["area"]["3-0"] > out["area"]["all"]       # the planted 3-0 lean shows up


def test_abs_fixes_figure(tmp_path):
    import numpy as np
    raw = tmp_path / "raw"
    raw.mkdir()
    df, _, ch = _advisor_season(2026, 20000, np.random.default_rng(5), with_challenges=True)
    df.to_parquet(raw / "statcast_2026_06.parquet")
    ch.to_parquet(raw / "abs_challenges_2026.parquet")
    out = abs_fixes(2026, raw_dir=raw, reports_dir=tmp_path / "rep")
    assert out["path"].exists() and 0 < out["fixed"] <= out["misses"]
