@echo off
echo ================================================
echo Fixing PyTorch GPU Support in Conda 3_9
echo ================================================
echo.

call conda activate 3_9

echo Step 1: Uninstalling CPU-only PyTorch...
pip uninstall -y torch torchvision torchaudio

echo.
echo Step 2: Installing PyTorch with CUDA 12.1...
pip install torch==2.1.2 torchvision==0.16.2 torchaudio==2.1.2 --index-url https://download.pytorch.org/whl/cu121

echo.
echo Step 3: Testing GPU...
python -c "import torch; print('CUDA Available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"

echo.
echo ================================================
echo Done! Restart your Streamlit app.
echo ================================================
pause
