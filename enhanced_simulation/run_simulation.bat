
@echo off
echo Installing requirements if needed...
pip install numpy matplotlib pandas scipy

echo Running WSN Enhanced Simulation...
python run_simulation.py
pause
