
from src.experiments.runner import ExperimentRunner

if __name__ == "__main__":
    runner = ExperimentRunner()
    runner.run_all()
    print("\nAll Experiments Completed. Check 'results/' folder for plots and tables.")
