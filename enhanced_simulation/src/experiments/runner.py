
import os
import pandas as pd
from src.simulation_engine import SimulationEngine
from src.utils.plotting import plot_metrics_with_error_bars, plot_bar_chart, plot_convergence, plot_master_dashboard

class ExperimentRunner:
    def __init__(self, output_dir="results"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def run_baseline_comparison(self):
        print("=== Running Baseline Comparison (10 seeds) ===")
        config = {
            'seeds': list(range(10)),
            'num_nodes': 100,
            'area_size': 200,
            'bs_position': (0, 0),
            'protocols': ['RL', 'Direct', 'LEACH', 'PEGASIS'] # Order of run
        }
        
        engine = SimulationEngine(config)
        results = engine.run()
        
        # 1. Plots
        print("Generating Charts...")
        plot_master_dashboard(results, "master_results_dashboard.png")
        plot_convergence(results, 'RL')
        
        plot_metrics_with_error_bars(results, 'alive', 'Alive Nodes', 'Network Lifetime', 'lifetime_comparison.png')
        plot_metrics_with_error_bars(results, 'pdr', 'PDR', 'Packet Delivery Ratio', 'pdr_comparison.png')
        
        # 2. Summary CSV
        summary_data = []
        for p in results:
            stats_ = results[p]['stats']
            summary_data.append({
                'Protocol': p,
                'FND': f"{stats_['fnd_mean']:.1f} ± {stats_['fnd_std']:.1f}",
                'LND': f"{stats_['lnd_mean']:.1f} ± {stats_['lnd_std']:.1f}",
                'PDR': f"{stats_['pdr_mean']:.4f} ± {stats_['pdr_std']:.4f}",
                'Energy (J)': f"{stats_['energy_mean']:.2f} ± {stats_['energy_std']:.2f}",
                'Memory (KB)': f"{stats_['params_mean'] * 24 / 1024:.2f}"
            })
        
        df = pd.DataFrame(summary_data)
        df.to_csv(f"{self.output_dir}/baseline_summary.csv", index=False)
        print("\nFinal Results Summary:")
        print(df)

    def run_all(self):
        self.run_baseline_comparison()
        # Ablation and Density can be added if needed, but primary focus is hierarchy
