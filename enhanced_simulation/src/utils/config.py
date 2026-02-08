
# Configuration for WSN Simulation - Research Focused

# Network Deployment
NUM_NODES = 100
AREA_SIZE = 200 
BS_POSITION = (0, 0)
NUM_ROUNDS = 1000

# Energy Model (Joules)
INIT_ENERGY = 0.5 
E_ELEC = 50e-9 
E_AMP_FS = 10e-12 
E_AMP_MP = 0.013e-12 # punish Direct 
PACKET_SIZE = 4000 
CTRL_PACKET_SIZE = 200 
D_ZERO = 65.0 

# Communication & Channel
COMM_RANGE = 65 

# Traffic
TRAFFIC_LOAD = 1 

# RL Parameters
ALPHA = 0.5 
GAMMA = 0.95 
EPSILON = 0.1 
