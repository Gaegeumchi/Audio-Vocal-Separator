@echo off
echo ================================================
echo Installing Audio Separator with GPU (Conda)
echo ================================================
echo.
echo Activating conda environment: 3_9
call conda activate 3_9

echo.
echo Current Python:
python --version

echo.
echo Step 1: Uninstalling existing PyTorch (if any)...
pip uninstall -y torch torchvision torchaudio

echo.
echo Step 2: Installing PyTorch with CUDA 12.1 support...
echo This may take a few minutes...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo.
echo Step 3: Installing other dependencies...
pip install -r requirements.txt

echo.
echo Step 4: Verifying GPU detection...
python check_gpu.py

echo.
echo ================================================
echo Installation Complete!
echo ================================================
echo.
echo To run the app:
echo 1. conda activate 3_9
echo 2. streamlit run app.py
echo.
pause
