
import numpy as np
from .config import E_ELEC, E_AMP_FS, E_AMP_MP

def calculate_tx_energy(distance, packet_size):
    """
    Calculate transmission energy using First Order Radio Model.
    """
    d0 = np.sqrt(E_AMP_FS / E_AMP_MP)
    if distance < d0:
        return (E_ELEC * packet_size) + (E_AMP_FS * packet_size * (distance ** 2))
    else:
        return (E_ELEC * packet_size) + (E_AMP_MP * packet_size * (distance ** 4))

def calculate_rx_energy(packet_size):
    """
    Calculate reception energy.
    """
    return E_ELEC * packet_size
