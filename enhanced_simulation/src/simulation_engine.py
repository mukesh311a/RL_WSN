
import numpy as np
import copy
from src.network import Network
from src.protocols.direct import DirectProtocol
from src.protocols.leach import LEACHProtocol
from src.protocols.pegasis import PEGASISProtocol
from src.protocols.rl import QLProtocol
from src.utils.stats import calculate_gini
from src.utils.config import NUM_ROUNDS, TRAFFIC_LOAD

class SimulationEngine:
    def __init__(self, config):
        self.config = config
        self.seeds = config.get('seeds', [42])
        self.protocols_to_run = config.get('protocols', ['Direct', 'LEACH', 'PEGASIS', 'RL'])
        self.results = {}

    def get_protocol(self, name, network):
        # Protocols/Variants
        if name in ['RL', 'RL_NoReward', 'RL_NoExploration']:
            return QLProtocol(network)
        if name == 'Direct': return DirectProtocol(network)
        if name == 'LEACH': return LEACHProtocol(network)
        if name == 'PEGASIS': return PEGASISProtocol(network)
        raise ValueError(f"Unknown Protocol: {name}")

    def run_single_seed(self, seed, protocol_name):
        np.random.seed(seed)
        network = Network(
            num_nodes=self.config.get('num_nodes', 100),
            area_size=self.config.get('area_size', 100),
            bs_position=self.config.get('bs_position', (50, 50))
        )
        protocol = self.get_protocol(protocol_name, network)
        
        metrics = {
            'alive_nodes': [], 'energy_consumption': [], 'pdr_history': [], 'gini_history': [],
            'fnd': None, 'hnd': None, 'lnd': None, 'overhead': {}
        }
        total_energy, total_sent, total_success = 0, 0, 0

        for r in range(NUM_ROUNDS):
            network.reset_round()
            protocol.setup_round(r)
            round_energy, round_sent, round_success = 0, 0, 0
            load = self.config.get('traffic_load', 1) 
            
            for node in network.get_alive_nodes():
                for _ in range(load):
                    success, _, e = network.route_packet(node, protocol)
                    round_energy += e
                    round_sent += 1
                    if success: round_success += 1

            total_energy += round_energy
            total_sent += round_sent
            total_success += round_success
            num_alive = len(network.get_alive_nodes())
            
            metrics['alive_nodes'].append(num_alive)
            metrics['energy_consumption'].append(total_energy)
            # Fix #1: Calculate PDR per round, not cumulatively
            metrics['pdr_history'].append(round_success / round_sent if round_sent > 0 else 0)
            # Fix #2: Only calculate Gini for alive nodes (energy > 0)
            alive_energies = [n.energy for n in network.nodes if n.energy > 0]
            metrics['gini_history'].append(calculate_gini(alive_energies) if alive_energies else 0.0)

            if metrics['fnd'] is None and num_alive < network.num_nodes: metrics['fnd'] = r
            if metrics['hnd'] is None and num_alive <= network.num_nodes / 2: metrics['hnd'] = r
            if metrics['lnd'] is None and num_alive == 0: metrics['lnd'] = r

        for k in ['fnd', 'hnd', 'lnd']: 
            if metrics[k] is None: metrics[k] = NUM_ROUNDS
        metrics['final_pdr'] = metrics['pdr_history'][-1]
        metrics['total_energy'] = total_energy
        if hasattr(protocol, 'get_overhead_metrics'): metrics['overhead'] = protocol.get_overhead_metrics()
        return metrics

    def run(self):
        print(f"Starting Simulation with {len(self.seeds)} seeds...")
        self.results = {p: {'runs': []} for p in self.protocols_to_run}
        for p_name in self.protocols_to_run:
            print(f"  Running Protocol: {p_name}")
            for seed in self.seeds:
                self.results[p_name]['runs'].append(self.run_single_seed(seed, p_name))
        self.aggregate_results()
        return self.results

    def aggregate_results(self):
        for p_name, data in self.results.items():
            runs = data['runs']
            data['stats'] = {
                'fnd_mean': np.mean([r['fnd'] for r in runs]), 'fnd_std': np.std([r['fnd'] for r in runs]),
                'hnd_mean': np.mean([r['hnd'] for r in runs]), 'hnd_std': np.std([r['hnd'] for r in runs]),
                'lnd_mean': np.mean([r['lnd'] for r in runs]), 'lnd_std': np.std([r['lnd'] for r in runs]),
                'pdr_mean': np.mean([r['final_pdr'] for r in runs]), 'pdr_std': np.std([r['final_pdr'] for r in runs]),
                'energy_mean': np.mean([r['total_energy'] for r in runs]), 'energy_std': np.std([r['total_energy'] for r in runs]),
                'time_mean': np.mean([r['overhead'].get('training_time_s', 0) for r in runs]),
                'params_mean': np.mean([r['overhead'].get('model_params', 0) for r in runs])
            }
            data['series'] = {}
            for k in ['alive_nodes', 'energy_consumption', 'pdr_history', 'gini_history']:
                arr = np.array([r[k] for r in runs])
                nk = k.replace('_nodes','').replace('_history','').replace('_consumption','')
                if k == 'alive_nodes': nk = 'alive'
                data['series'][f"{nk}_mean"] = np.mean(arr, axis=0)
                data['series'][f"{nk}_std"] = np.std(arr, axis=0)

            if 'RL' in p_name:
                for k in ['q_delta_history', 'reward_history', 'entropy_history']:
                    histories = [r['overhead'].get(k, []) for r in runs if len(r['overhead'].get(k, [])) > 0]
                    if histories:
                        min_len = min(len(h) for h in histories)
                        arr = np.array([h[:min_len] for h in histories])
                        data['series'][f"{k}_mean"] = np.mean(arr, axis=0)
                        data['series'][f"{k}_std"] = np.std(arr, axis=0)
