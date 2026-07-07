import pytest

from bwp_optimizer.stats import describe_mean, t_critical_95


def test_t_critical_for_three_samples():
    assert t_critical_95(3) == 4.303


def test_describe_mean_uses_student_interval_and_bounds():
    result = describe_mean([1.0, 2.0, 3.0])
    assert result["mean"] == 2.0
    assert result["std"] == 1.0
    assert result["ci95_half_width"] == pytest.approx(4.303 / 3**0.5)
    assert result["ci95_low"] == 0.0

    ratio = describe_mean([0.99, 1.0, 1.0], upper_bound=1.0)
    assert 0.0 <= ratio["ci95_low"] <= ratio["mean"]
    assert ratio["ci95_high"] == 1.0
