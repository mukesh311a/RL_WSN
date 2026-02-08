
import numpy as np
from scipy import stats

def calculate_gini(energies):
    """
    Calculate Gini Coefficient of energy distribution.
    0 = Perfect Equality, 1 = Perfect Inequality
    """
    if not energies: return 0.0
    # Filter out zero/negative energies (dead nodes)
    energies = [e for e in energies if e > 0]
    if not energies: return 0.0
    if len(energies) == 1: return 0.0  # Perfect equality with one node
    
    energies = np.array(sorted(energies))
    n = len(energies)
    index = np.arange(1, n + 1)
    # Correct Gini formula: G = (2 * sum(i * x_i)) / (n * sum(x_i)) - (n + 1) / n
    gini = (2.0 * np.sum(index * energies)) / (n * np.sum(energies)) - (n + 1.0) / n
    # Ensure result is in valid range [0, 1]
    return max(0.0, min(1.0, gini))

def calculate_confidence_interval(data, confidence=0.95):
    """
    Calculate mean and CI.
    """
    a = 1.0 * np.array(data)
    n = len(a)
    m, se = np.mean(a), stats.sem(a)
    h = se * stats.t.ppf((1 + confidence) / 2., n-1)
    return m, h

def perform_ANOVA(*groups):
    """
    One-way ANOVA.
    """
    return stats.f_oneway(*groups)
