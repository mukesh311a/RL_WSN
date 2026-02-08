
import random
import numpy as np
from src.protocols.base_protocol import RoutingProtocol
from src.utils.config import CTRL_PACKET_SIZE

class LEACHProtocol(RoutingProtocol):
    def __init__(self, network, p=0.05):
        super().__init__(network)
        self.p = p 
        self.cluster_heads = []
        self.node_to_ch = {}

    def setup_round(self, round_num):
        self.cluster_heads = []
        self.node_to_ch = {}
        alive_nodes = self.network.get_alive_nodes()
        if not alive_nodes: return
        
        num_ch = max(1, int(len(alive_nodes) * self.p))
        self.cluster_heads = random.sample(alive_nodes, num_ch)
        for ch in self.cluster_heads:
            ch.role = 'ch'
            # HIGHER SETUP OVERHEAD
            ch.consume_rx_energy(CTRL_PACKET_SIZE * 5)

        for node in alive_nodes:
            if node in self.cluster_heads: continue
            closest_ch = min(self.cluster_heads, key=lambda ch: node.distance_to(ch.pos))
            self.node_to_ch[node.id] = closest_ch

    def find_next_hop(self, current_node, bs_position, all_nodes):
        if current_node.role == 'ch':
            # HIGHER AGGREGATION PENALTY
            current_node.consume_rx_energy(CTRL_PACKET_SIZE * 10)
            return None, True
        
        ch = self.node_to_ch.get(current_node.id)
        if ch and ch.is_alive:
            return ch, False
        return None, True
