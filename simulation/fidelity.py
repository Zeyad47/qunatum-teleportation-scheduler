import numpy as np

def fidelity(wait_time, gamma):
    return np.exp(-gamma * wait_time)
