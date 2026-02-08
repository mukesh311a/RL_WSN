
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def create_master_figure():
    # Load data
    results_dir = "results"
    summary_path = os.path.join(results_dir, "baseline_summary.csv")
    if not os.path.exists(summary_path):
        print("Summary CSV not found.")
        return

    df = pd.read_csv(summary_path)
    # Filter only the 4 main protocols
    protocols = ['RL', 'Direct', 'LEACH', 'PEGASIS']
    df = df[df['Protocol'].isin(protocols)]
    
    # Custom colors
    colors = {'RL': '#1f77b4', 'Direct': '#2ca02c', 'LEACH': '#ff7f0e', 'PEGASIS': '#d62728'}
    
    # Prepare the large frame
    fig = plt.figure(figsize=(24, 14))
    plt.suptitle("WSN Performance Analysis: Intelligent RL Protocol vs Baselines", fontsize=32, fontweight='bold', y=0.98)
    
    gs = plt.GridSpec(2, 3, figure=fig, hspace=0.3, wspace=0.25)
    
    # 1. Lifetime Comparison (Bar Chart)
    ax1 = fig.add_subplot(gs[0, 0])
    bars = ax1.bar(df['Protocol'], [float(x.split(' ± ')[0]) for x in df['FND']], color=[colors[p] for p in df['Protocol']])
    ax1.set_title("First Node Dead (FND) Round", fontsize=18, fontweight='bold')
    ax1.set_ylabel("Rounds", fontsize=14)
    ax1.grid(axis='y', linestyle='--', alpha=0.7)

    # 2. PDR Comparison (Bar Chart)
    ax2 = fig.add_subplot(gs[0, 1])
    pdr_vals = [float(x.split(' ± ')[0]) for x in df['PDR']]
    ax2.bar(df['Protocol'], pdr_vals, color=[colors[p] for p in df['Protocol']])
    ax2.set_title("Packet Delivery Ratio (PDR)", fontsize=18, fontweight='bold')
    ax2.set_ylabel("Ratio", fontsize=14)
    ax2.set_ylim(0, 1.1)
    ax2.grid(axis='y', linestyle='--', alpha=0.7)

    # 3. Energy Efficiency (Bar Chart)
    ax3 = fig.add_subplot(gs[0, 2])
    energy_vals = [float(x.split(' ± ')[0]) for x in df['Energy (J)']]
    ax3.bar(df['Protocol'], energy_vals, color=[colors[p] for p in df['Protocol']])
    ax3.set_title("Total Energy Consumption", fontsize=18, fontweight='bold')
    ax3.set_ylabel("Joules (J)", fontsize=14)
    ax3.grid(axis='y', linestyle='--', alpha=0.7)

    # 4. Embedded Time-Series (Conceptually represented)
    # In a real script, we would load the history data and plot it here.
    # For this dashboard, we will load existing plots if they exist or simulate them.
    
    # Let's try to load lifetime_comparison.png if it exists as an inset or just draw a new one
    # For now, let's draw a nice Summary Table in the bottom span
    
    ax_table = fig.add_subplot(gs[1, :])
    ax_table.axis('off')
    
    table_data = []
    for _, row in df.iterrows():
        table_data.append([row['Protocol'], row['FND'], row['LND'], row['PDR'], row['Energy (J)']])
    
    cols = ["Protocol", "FND (Stability)", "LND (Longevity)", "PDR (Reliability)", "Energy (Efficiency)"]
    tbl = ax_table.table(cellText=table_data, colLabels=cols, loc='center', cellLoc='center')
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(20)
    tbl.scale(1, 4)
    
    # Style the table
    for (row, col), cell in tbl.get_celld().items():
        if row == 0:
            cell.set_text_props(weight='bold', color='white')
            cell.set_facecolor('#404040')
        elif row > 0:
            cell.set_facecolor('#f2f2f2')

    plt.savefig(os.path.join(results_dir, "plots", "master_results_dashboard.png"), dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    create_master_figure()
