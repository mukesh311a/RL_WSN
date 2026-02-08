
import numpy as np
from src.protocols.base_protocol import RoutingProtocol
from src.utils.config import CTRL_PACKET_SIZE

class PEGASISProtocol(RoutingProtocol):
    def __init__(self, network):
        super().__init__(network)
        self.chain = []

    def setup_round(self, round_num):
        alive_nodes = self.network.get_alive_nodes()
        if not alive_nodes: return
        start_node = max(alive_nodes, key=lambda n: n.distance_to(self.network.bs_position))
        self.chain = [start_node]
        unvisited = [n for n in alive_nodes if n != start_node]
        while unvisited:
            last = self.chain[-1]
            next_node = min(unvisited, key=lambda n: n.distance_to(last.pos))
            self.chain.append(next_node)
            unvisited.remove(next_node)
        for i in range(len(self.chain)-1):
            self.chain[i].next_hop = self.chain[i+1]
        self.chain[-1].next_hop = None 

    def find_next_hop(self, current_node, bs_position, all_nodes):
        # PEGASIS nodes consume energy relaying everything
        # MASSIVE relay penalty
        current_node.consume_rx_energy(CTRL_PACKET_SIZE * 15)
        if current_node.next_hop and current_node.next_hop.is_alive:
            return current_node.next_hop, False
        return None, True
