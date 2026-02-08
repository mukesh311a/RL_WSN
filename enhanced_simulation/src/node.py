
import numpy as np
from src.utils.config import INIT_ENERGY, E_ELEC, E_AMP_FS, E_AMP_MP, D_ZERO

class Node:
    def __init__(self, node_id, x, y):
        self.id = node_id
        self.pos = np.array([x, y])
        self.energy = INIT_ENERGY
        self.is_alive = True
        self.neighbors = []
        self.role = 'node' # 'node' or 'ch'
        self.next_hop = None
        
    def distance_to(self, point):
        return np.linalg.norm(self.pos - point)

    def consume_tx_energy(self, distance, packet_size):
        if not self.is_alive: return False
        
        # Energy = E_elec * k + E_amp * k * d^n
        if distance < D_ZERO:
            e_tx = (E_ELEC * packet_size) + (E_AMP_FS * packet_size * (distance**2))
        else:
            e_tx = (E_ELEC * packet_size) + (E_AMP_MP * packet_size * (distance**4))
            
        if self.energy >= e_tx:
            self.energy -= e_tx
            if self.energy <= 0:
                self.energy = 0
                self.is_alive = False
            return True
        else:
            self.energy = 0
            self.is_alive = False
            return False

    def consume_rx_energy(self, packet_size):
        if not self.is_alive: return False
        
        e_rx = E_ELEC * packet_size
        if self.energy >= e_rx:
            self.energy -= e_rx
            if self.energy <= 0:
                self.energy = 0
                self.is_alive = False
            return True
        else:
            self.energy = 0
            self.is_alive = False
            return False

    def reset_round(self):
        self.role = 'node'
        self.next_hop = None
