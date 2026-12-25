"""Small Python version of the AIF network (Aksoy & Shouval 2022).

"""
import numpy as np

# Values from training_with_ican.m
DT = 0.2          # ms, time step
GL = 0.05         # mS, leak conductance
TS = 20.0         # ms, synapse
TR = 50.0         # ms, firing-rate estimate
TCA = 100.0       # ms, calcium
RO = 0.787        # calcium added by each spike
THETA_CA = 1.0    # calcium level that half-opens I_CAN
HILL = 4          # Hill coefficient
ROS = 1 / 7       # synaptic opening per spike
EE = 55.0         # mV, excitatory reversal
ECAN = 80.0       # mV, I_CAN reversal
VTH = 15.0        # mV, threshold
JEXT = 0.021      # external weight
PINPUT = 175.0    # Hz, input rate


def ican_conductance(calcium, gmax):
    """I_CAN conductance: a Hill function of calcium."""
    return gmax * calcium**HILL / (calcium**HILL + THETA_CA**HILL)


def make_connections(n, sparseness, rng):
    """Random connection matrix. No neuron connects to itself."""
    L = np.zeros(n * n)
    L[rng.permutation(n * n)[:int(sparseness * n * n)]] = 1
    L = L.reshape(n, n)
    np.fill_diagonal(L, 0)
    return L


def simulate(jrec, gmax, n=1000, runtime=600.0, input_end=100.0, seed=0):
    """Run one trial. Returns the mean firing rate (Hz) at every step and the spike count."""
    rng = np.random.default_rng(seed)
    Linput = make_connections(n, 0.1, rng)
    Lrec = make_connections(n, 0.1, rng)

    V = 0.1 * np.ones(n)
    CA = np.zeros(n)
    rate = np.zeros(n)
    Sext = np.zeros(n)
    Srec = np.zeros(n)
    dirac = np.zeros(n)

    steps = round(runtime / DT)
    mean_rate = np.zeros(steps)
    n_spikes = 0

    for step in range(steps):
        t = step * DT

        # Poisson input, on only at the start of the trial
        if 0 < t < input_end:
            pre = Linput @ (rng.random(n) < DT * PINPUT / 1000)
        else:
            pre = np.zeros(n)

        # Calcium rises with each spike and opens I_CAN
        CA = CA - DT * CA / TCA + RO * dirac
        gcan = ican_conductance(CA, gmax)

        # Synapses
        Sext = Sext + DT * (-Sext / TS + ROS * (1 - Sext) * pre)
        Srec = Srec + DT * (-Srec / TS + ROS * (1 - Srec) * dirac)

        # Voltage: leak + recurrent + I_CAN + external
        recurrent = jrec * (Lrec @ Srec) if jrec else 0.0
        V = V + DT * (-GL * V + recurrent * (EE - V)
                      + gcan * (ECAN - V) + JEXT * Sext * (EE - V))

        # Spike and reset
        fired = V > VTH
        V[fired] = 0.0
        dirac = fired.astype(float)
        n_spikes += int(fired.sum())

        rate = rate + (-DT * rate + dirac) / TR
        mean_rate[step] = 1000 * rate.mean()

    return mean_rate, n_spikes


def decay_time(mean_rate, level=5):
    """Last time (ms) at which the mean rate, rounded, is still at least `level` Hz."""
    active = np.flatnonzero(np.round(mean_rate) >= level)
    return 0.0 if len(active) == 0 else float((active[-1] + 1) * DT)
