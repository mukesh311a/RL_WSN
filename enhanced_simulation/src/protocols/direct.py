
from src.protocols.base_protocol import RoutingProtocol

class DirectProtocol(RoutingProtocol):
    def setup_round(self, round_num):
        # Direct does not need complex round setup
        pass

    def find_next_hop(self, current_node, bs_position, all_nodes):
        # Direct is simple: Send straight to BS
        return None, True
