import random
import numpy as np
from .scheduler import FIFOQueue, LIFOQueue, FIFOPushOutQueue, LIFOPushOutQueue
from .fidelity import fidelity

class QuantumNodeSimulator:
    """
    Two independent Poisson processes:
      - EPR generation into memory at rate mu
      - Teleportation demand at rate lambda_
    Memory items carry their generation timestamp; fidelity depends on age at service.
    Policies decide WHICH stored qubit gets used (FIFO/LIFO) and WHAT happens on overflow (PO vs non-PO).
    """
    def __init__(self, lambda_, mu, gamma, buffer_size, policy="LIFO-PO", seed=None):
        self.lambda_ = float(lambda_)       # demand rate
        self.mu = float(mu)                 # EPR generation rate
        self.gamma = float(gamma)           # decoherence rate
        self.buffer_size = int(buffer_size)
        self.policy = policy

        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        if policy == "FIFO":
            self.store = FIFOQueue(self.buffer_size)
        elif policy == "LIFO":
            self.store = LIFOQueue(self.buffer_size)
        elif policy == "FIFO-PO":
            self.store = FIFOPushOutQueue(self.buffer_size)
        elif policy == "LIFO-PO":
            self.store = LIFOPushOutQueue(self.buffer_size)
        else:
            raise ValueError(f"Unknown policy: {policy}")

    def run(self, horizon_events=200000):
        """
        Simulate until a total of `horizon_events` events (arrivals + services) have occurred.
        We drive time by competing exponentials for the next event (min of two).
        Returns average fidelity over successful teleportations.
        """
        t = 0.0
        teleported_fidelities = []

        # draw initial next-event times
        next_gen = random.expovariate(self.mu)        # EPR generation event time from now
        next_demand = random.expovariate(self.lambda_) # demand event time from now

        events_done = 0
        while events_done < horizon_events:
            # choose which event fires next
            if next_gen < next_demand:
                # EPR generation occurs
                t += next_gen
                # decrement the other clock by the time that passed
                next_demand -= next_gen

                # Store the new EPR (timestamp = t). Queue enforces pushout or drop-new.
                self.store.enqueue(t)

                # draw a new gen interarrival
                next_gen = random.expovariate(self.mu)
            else:
                # Demand occurs
                t += next_demand
                # decrement the other clock
                next_gen -= next_demand

                # If memory non-empty, teleport using policy's dequeue
                if len(self.store) > 0:
                    gen_time = self.store.dequeue()
                    age = t - gen_time
                    teleported_fidelities.append(fidelity(age, self.gamma))
                # else: lost demand (no pair available)

                # draw a new demand interarrival
                next_demand = random.expovariate(self.lambda_)

            events_done += 1

        return float(np.mean(teleported_fidelities)) if teleported_fidelities else 0.0
