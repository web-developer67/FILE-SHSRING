<#
PowerShell helper to create a virtual environment and install dependencies.
Usage:
  1) Open PowerShell
  2) Run: .\scripts\setup_env.ps1
  3) Activate the venv: .\.venv\Scripts\Activate.ps1
#>

set -e

Write-Host "Creating virtual environment in .venv..."
python -m venv .venv

Write-Host "Activating venv and upgrading pip..."
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip

Write-Host "Installing requirements..."
pip install -r requirements.txt

Write-Host "Setup complete. Activate the environment with: .\.venv\Scripts\Activate.ps1"
