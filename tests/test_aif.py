import numpy as np
import pytest

from aif import decay_time, ican_conductance, simulate


# test I_CAN formula: closed without calcium, half open at theta
def test_ican_is_half_open_at_theta():
    assert ican_conductance(0.0, gmax=0.0135) == 0
    assert ican_conductance(1.0, gmax=0.0135) == pytest.approx(0.0135 / 2)


# test silence without input
def test_no_input_gives_no_spikes():
    _, n_spikes = simulate(jrec=0.0, gmax=0.0135, n=100, runtime=100, input_end=0)
    assert n_spikes == 0


# test same seed, same result
def test_same_seed_gives_same_result():
    a, _ = simulate(jrec=0.0, gmax=0.0135, runtime=150, seed=3)
    b, _ = simulate(jrec=0.0, gmax=0.0135, runtime=150, seed=3)
    assert a.max() > 0
    assert np.array_equal(a, b)


# test activity lasts longer with I_CAN
def test_ican_makes_activity_last_longer():
    without, _ = simulate(jrec=0.0, gmax=0.0)
    with_ican, _ = simulate(jrec=0.0, gmax=0.0135)
    assert decay_time(without) > 100
    assert decay_time(with_ican) > decay_time(without) + 20
