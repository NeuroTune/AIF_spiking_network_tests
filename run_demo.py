# plot firing rate without and with I_CAN
import matplotlib.pyplot as plt
import numpy as np

from aif import DT, simulate

lif, _ = simulate(jrec=0.0, gmax=0.0)
aif, _ = simulate(jrec=0.0, gmax=0.0135)
t = np.arange(len(lif)) * DT

plt.figure(figsize=(5, 3))
plt.plot(t, lif, label="LIF")
plt.plot(t, aif, label="AIF")
plt.xlabel("Time (ms)")
plt.ylabel("Firing rate (Hz)")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig("firing_rate.png", dpi=150)
