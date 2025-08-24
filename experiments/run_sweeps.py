import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from simulation.simulator import QuantumNodeSimulator

RESULTS_DIR = "report/figures"

def ensure_dirs():
    os.makedirs(RESULTS_DIR, exist_ok=True)

def run_buffer_sweep(policies, buffer_sizes, lambda_=0.9, mu=1.0, gamma=0.2, horizon_events=200000):
    """Sweep over buffer sizes"""
    results = {p: [] for p in policies}

    for B in buffer_sizes:
        print(f"Running buffer size B={B}")
        for p in policies:
            sim = QuantumNodeSimulator(lambda_=lambda_, mu=mu, gamma=gamma, buffer_size=B, policy=p, seed=42)
            avg_fid = sim.run(horizon_events=horizon_events)
            results[p].append(avg_fid)

    return results

def run_gamma_sweep(policies, gammas, lambda_=0.9, mu=1.0, buffer_size=8, horizon_events=200000):
    """Sweep over decoherence rates"""
    results = {p: [] for p in policies}

    for g in gammas:
        print(f"Running gamma={g}")
        for p in policies:
            sim = QuantumNodeSimulator(lambda_=lambda_, mu=mu, gamma=g, buffer_size=buffer_size, policy=p, seed=42)
            avg_fid = sim.run(horizon_events=horizon_events)
            results[p].append(avg_fid)

    return results

def plot_sweep(x_vals, results, xlabel, sweep_name):
    for policy, vals in results.items():
        plt.figure()
        plt.plot(x_vals, vals, marker='o')
        plt.xlabel(xlabel)
        plt.ylabel("Average Fidelity")
        plt.title(f"{policy} {sweep_name}")
        plt.grid(True)
        plt.savefig(f"{RESULTS_DIR}/{policy}_{sweep_name}.png", dpi=180, bbox_inches="tight")
        plt.show()

    # Combined plot
    plt.figure()
    for policy, vals in results.items():
        plt.plot(x_vals, vals, marker='o', label=policy)
    plt.xlabel(xlabel)
    plt.ylabel("Average Fidelity")
    plt.title(f"Comparison {sweep_name}")
    plt.legend()
    plt.grid(True)
    plt.savefig(f"{RESULTS_DIR}/comparison_{sweep_name}.png", dpi=180, bbox_inches="tight")
    plt.show()

def save_csv(x_vals, results, filename):
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        header = ['X'] + list(results.keys())
        writer.writerow(header)
        for i, x in enumerate(x_vals):
            row = [x] + [results[p][i] for p in results.keys()]
            writer.writerow(row)

def main():
    ensure_dirs()
    policies = ["FIFO", "LIFO", "FIFO-PO", "LIFO-PO"]

    # 1) Buffer sweep
    buffer_sizes = [4, 8, 12, 16]
    buf_results = run_buffer_sweep(policies, buffer_sizes)
    plot_sweep(buffer_sizes, buf_results, xlabel="Buffer size B", sweep_name="BufferSweep")
    save_csv(buffer_sizes, buf_results, f"{RESULTS_DIR}/buffer_sweep.csv")

    # 2) Decoherence sweep
    gammas = [0.05, 0.1, 0.2, 0.4]
    gamma_results = run_gamma_sweep(policies, gammas)
    plot_sweep(gammas, gamma_results, xlabel="Decoherence rate γ", sweep_name="GammaSweep")
    save_csv(gammas, gamma_results, f"{RESULTS_DIR}/gamma_sweep.csv")

if __name__ == "__main__":
    main()
