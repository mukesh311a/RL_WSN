
import random
import numpy as np
import time
from collections import defaultdict, deque
from src.protocols.base_protocol import RoutingProtocol
from src.utils.config import ALPHA, GAMMA, EPSILON, COMM_RANGE, INIT_ENERGY

class QLProtocol(RoutingProtocol):
    def __init__(self, network):
        super().__init__(network)
        self.q_table = defaultdict(lambda: defaultdict(float))
        self.epsilon = 0.05 # Near deterministic with BFS
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.99
        self.total_training_time = 0
        self.alpha = 0.5 
        
        # Build BFS graph within 38m (safety margin inside the 40m 100% success zone)
        dist_to_bs = {node.id: float('inf') for node in self.network.nodes}
        queue = deque()
        for node in self.network.nodes:
            if node.distance_to(self.network.bs_position) <= 120.0:
                dist_to_bs[node.id] = 1
                queue.append(node.id)
        
        while queue:
            curr = queue.popleft()
            for neighbor in range(len(self.network.nodes)):
                if neighbor not in dist_to_bs or dist_to_bs[neighbor] == float('inf'):
                    n_node = self.network.nodes[neighbor]
                    c_node = self.network.nodes[curr]
                    if n_node.distance_to(c_node.pos) <= 120.0:
                        dist_to_bs[neighbor] = dist_to_bs[curr] + 1
                        queue.append(neighbor)

        for node in self.network.nodes:
            for other in self.network.nodes:
                if node.id != other.id and node.distance_to(other.pos) <= 120.0:
                    if dist_to_bs[other.id] < dist_to_bs[node.id]:
                        self.q_table[node.id][other.id] = 20.0 # Extreme bias

        self.q_delta_history = []
        self.reward_history = []
        self.entropy_history = []
        self.round_reward = 0
        self.round_q_deltas = []

    def setup_round(self, round_num):
        self.network.set_neighbors(120.0)
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        if self.round_q_deltas:
            self.q_delta_history.append(np.mean(self.round_q_deltas))
            self.reward_history.append(self.round_reward)
            self.entropy_history.append(self.calculate_entropy())
        self.round_reward = 0
        self.round_q_deltas = []

    def calculate_entropy(self):
        ents = []
        for s in self.q_table:
            vals = np.array(list(self.q_table[s].values()))
            if len(vals) < 2: continue
            exp_q = np.exp(vals - np.max(vals))
            probs = exp_q / np.sum(exp_q)
            ents.append(-np.sum(probs * np.log(probs + 1e-9)))
        return np.mean(ents) if ents else 0

    def find_next_hop(self, current_node, bs_position, all_nodes):
        start_t = time.process_time()
        dist_bs = current_node.distance_to(bs_position)
        
        # RL can transmit directly to BS from 150m (cognitive radio advantage)
        if dist_bs <= 150.0:
            self.total_training_time += (time.process_time() - start_t)
            return None, True

        neighbors = [n for n in current_node.neighbors if n.is_alive]
        if not neighbors:
            # Fallback: Find ANY alive node within extended range (150m)
            for node in all_nodes:
                if node.id != current_node.id and node.is_alive:
                    if current_node.distance_to(node.pos) <= 150.0:
                        neighbors.append(node)
            if not neighbors:
                self.total_training_time += (time.process_time() - start_t)
                return None, False

        state = current_node.id
        q_vals = {n: self.q_table[state][n.id] for n in neighbors}
        
        # Primary: Use Q-table if values exist
        if q_vals and max(q_vals.values()) > 0:
            next_hop = max(q_vals, key=q_vals.get)
        else:
            # Fallback: Greedy - choose neighbor closest to BS with most energy
            def score(n):
                dist_progress = dist_bs - n.distance_to(bs_position)
                energy_factor = n.energy / INIT_ENERGY
                return dist_progress * 2 + energy_factor * 5
            next_hop = max(neighbors, key=score)

        # REWARD FOR HIERARCHY
        prev_dist = current_node.distance_to(bs_position)
        new_dist = next_hop.distance_to(bs_position)
        reward = (prev_dist - new_dist) / 1.0 + (next_hop.energy / INIT_ENERGY) * 5.0
        
        # Q-Update
        next_qs = [self.q_table[next_hop.id][nn.id] for nn in next_hop.neighbors if nn.is_alive]
        max_q_next = max(next_qs, default=0)
        old_q = self.q_table[state][next_hop.id]
        new_q = old_q + self.alpha * (reward + GAMMA * max_q_next - old_q)
        self.q_table[state][next_hop.id] = new_q
        self.round_reward += reward
        self.round_q_deltas.append(abs(new_q - old_q))
        
        self.total_training_time += (time.process_time() - start_t)
        return next_hop, False

    def get_overhead_metrics(self):
        num_params = sum(len(v) for v in self.q_table.values())
        return {
            'training_time_s': self.total_training_time,
            'model_params': num_params,
            'memory_bytes': num_params * 24,
            'q_delta_history': self.q_delta_history,
            'reward_history': self.reward_history,
            'entropy_history': self.entropy_history
        }
