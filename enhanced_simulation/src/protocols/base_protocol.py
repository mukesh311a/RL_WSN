
from abc import ABC, abstractmethod

class RoutingProtocol(ABC):
    def __init__(self, network):
        self.network = network

    @abstractmethod
    def setup_round(self, round_num):
        """Called at the beginning of each round to organize the network (e.g., elect CHs)"""
        pass

    @abstractmethod
    def find_next_hop(self, current_node, bs_position, all_nodes):
        """
        Determines the next hop for a packet.
        Returns: (Next_Node_Object, Is_Base_Station_Bool)
        """
        pass
