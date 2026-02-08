
import matplotlib.pyplot as plt
import numpy as np
import os

# Journal-ready Color Palette
COLORS = {
    'RL': '#1f77b4',      # Deep Blue
    'Direct': '#2ca02c',  # Forest Green
    'LEACH': '#ff7f0e',   # Industrial Orange
    'PEGASIS': '#d62728'  # Crimson Red
}

def save_plot(fig, filename, folder="results/plots"):
    os.makedirs(folder, exist_ok=True)
    fig.savefig(f"{folder}/{filename}", dpi=300, bbox_inches='tight')
    plt.close(fig)

def setup_ax(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

def plot_metrics_with_error_bars(results, metric_key, ylabel, title, filename):
    fig, ax = plt.subplots(figsize=(10, 6))
    
    rounds = np.arange(len(results[list(results.keys())[0]]['series'][f'{metric_key}_mean']))
    
    for p_name, data in results.items():
        if f'{metric_key}_mean' not in data['series']: continue
        m = data['series'][f'{metric_key}_mean']
        s = data['series'][f'{metric_key}_std']
        color = COLORS.get(p_name, '#555555')
        
        ax.plot(rounds, m, label=p_name, color=color, linewidth=2.5)
        ax.fill_between(rounds, m - s, m + s, color=color, alpha=0.15)
        
    setup_ax(ax, title, "Simulation Rounds", ylabel)
    ax.legend(fontsize=10, frameon=True, loc='best')
    save_plot(fig, filename)

def plot_bar_chart(results, metric_key, ylabel, title, filename):
    fig, ax = plt.subplots(figsize=(8, 6))
    protocols = list(results.keys())
    means = [results[p]['stats'][f'{metric_key}_mean'] for p in protocols]
    stds = [results[p]['stats'][f'{metric_key}_std'] for p in protocols]
    colors = [COLORS.get(p, '#555555') for p in protocols]
    
    ax.bar(protocols, means, yerr=stds, capsize=8, alpha=0.85, color=colors, edgecolor='black', linewidth=1)
    setup_ax(ax, title, "Protocols", ylabel)
    save_plot(fig, filename)

def plot_master_dashboard(results, filename="master_results_dashboard.png"):
    plt.rcParams["font.family"] = "sans-serif"
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle("Comprehensive Performance Hierarchy Analysis (WSN-RL)", fontsize=22, fontweight='bold', y=0.98)
    
    metrics = [
        ('alive', 'Alive Nodes (Retention)', 'count'),
        ('energy', 'Cumulative Energy Loss', 'Joules (J)'),
        ('pdr', 'Packet Delivery Ratio (Reliability)', 'PDR (0 to 1)'),
        ('gini', 'Energy Inequality (Fairness)', 'Gini Coefficient')
    ]
    
    for idx, (key, title, ylabel) in enumerate(metrics):
        ax = axes[idx // 2, idx % 2]
        for p in results:
            if f'{key}_mean' in results[p]['series']:
                m = results[p]['series'][f'{key}_mean']
                s = results[p]['series'][f'{key}_std']
                color = COLORS.get(p, '#555555')
                ax.plot(m, label=p, color=color, linewidth=2.5)
                ax.fill_between(range(len(m)), m-s, m+s, color=color, alpha=0.1)
        
        setup_ax(ax, title, "Simulation Rounds", ylabel)
        if idx == 0: ax.legend()
        
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    save_plot(fig, filename)

def plot_convergence(results, protocol_name):
    if protocol_name not in results: return
    series = results[protocol_name]['series']
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Q-Delta
    if 'q_delta_history_mean' in series:
        m, s = series['q_delta_history_mean'], series['q_delta_history_std']
        ax1.plot(m, color=COLORS['RL'], linewidth=2)
        ax1.fill_between(range(len(m)), m-s, m+s, color=COLORS['RL'], alpha=0.2)
        setup_ax(ax1, "Optimization Convergence (ΔQ)", "Rounds", "Avg Delta Q")
        
    # Entropy
    if 'entropy_history_mean' in series:
        m, s = series['entropy_history_mean'], series['entropy_history_std']
        ax2.plot(m, color='#7f7f7f', linewidth=2)
        ax2.fill_between(range(len(m)), m-s, m+s, color='#7f7f7f', alpha=0.2)
        setup_ax(ax2, "Policy Specialization (Entropy)", "Rounds", "Entropy H(π)")
        
    plt.tight_layout()
    save_plot(fig, f"{protocol_name}_convergence_analysis.png")
