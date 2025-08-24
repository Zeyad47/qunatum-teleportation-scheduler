import os
import numpy as np
import matplotlib.pyplot as plt
from simulation.simulator import QuantumNodeSimulator

RESULTS_DIR = "experiments/results"

def ensure_dirs():
    os.makedirs(RESULTS_DIR, exist_ok=True)

def run_experiment(policies, mu=1.0, gamma=0.1, buffer_size=10, horizon_events=200000, rhos=None, seed=123):
    if rhos is None:
        rhos = np.linspace(0.1, 1.5, 12)
    results = {p: [] for p in policies}

    for rho in rhos:
        lambda_ = rho * mu
        for p in policies:
            sim = QuantumNodeSimulator(lambda_=lambda_, mu=mu, gamma=gamma,
                                       buffer_size=buffer_size, policy=p, seed=seed)
            avg_fid = sim.run(horizon_events=horizon_events)
            results[p].append(avg_fid)

    return rhos, results

def plot_individual(rhos, results):
    for policy, vals in results.items():
        plt.figure()
        plt.plot(rhos, vals, marker='o')
        plt.xlabel("Load ρ = λ/μ")
        plt.ylabel("Average fidelity")
        plt.title(f"{policy} performance vs load (buffer fixed)")
        plt.grid(True)
        plt.savefig(f"{RESULTS_DIR}/{policy}_vs_load.png", dpi=180, bbox_inches="tight")
        plt.show()

def plot_combined(rhos, results, title_suffix="(buffer fixed)"):
    plt.figure()
    for policy, vals in results.items():
        plt.plot(rhos, vals, marker='o', label=policy)
    plt.xlabel("Load ρ = λ/μ")
    plt.ylabel("Average fidelity")
    plt.title(f"Policy comparison {title_suffix}")
    plt.legend()
    plt.grid(True)
    plt.savefig(f"{RESULTS_DIR}/policies_comparison_vs_load.png", dpi=180, bbox_inches="tight")
    plt.show()

def main():
    ensure_dirs()
    policies = ["FIFO", "LIFO", "FIFO-PO", "LIFO-PO"]

    # Example settings: strong enough decoherence to highlight policy differences
    mu = 1.0
    gamma = 0.2
    buffer_size = 8
    rhos = np.linspace(0.2, 1.6, 12)

    rhos, results = run_experiment(policies, mu=mu, gamma=gamma,
                                   buffer_size=buffer_size, rhos=rhos, horizon_events=250000, seed=42)

    plot_individual(rhos, results)
    plot_combined(rhos, results, title_suffix=f"(B={buffer_size}, γ={gamma}, μ={mu})")

if __name__ == "__main__":
    main()
