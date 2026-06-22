@echo off
cd /d "%~dp0"
echo Installing/updating required packages...
python -m pip install -r requirements.txt
echo Starting HydrogenOrg Public Simulation Layer...
python -m streamlit run public_simulation_app.py
pause
