# AIF network: tests and CI

A short version of the active integrate-and-fire (AIF) network from [Aksoy & Shouval (2022)](https://doi.org/10.1007/s10827-021-00797-2), with automated tests.

It simulates one trial and does not include training or the predictions.  
The original MATLAB code is in [AIF-Spiking-Neural-Network](https://github.com/NeuroTune/AIF-Spiking-Neural-Network).

![Firing rate of the network without (LIF) and with (AIF) I_CAN](firing_rate.png)

## Tests

- I_CAN is closed without calcium and half open at theta
- No input gives no spikes
- The same seed gives the same result
- Activity lasts longer with I_CAN

GitHub Actions runs them at every push.

## Run

```bash
pip install -r requirements.txt
python run_demo.py
python -m pytest -v
```

Tested with Python 3.13.

