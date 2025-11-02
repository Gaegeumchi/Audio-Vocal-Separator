import torch
import sys

print("="*50)
print("GPU Detection Check")
print("="*50)

print(f"\nPython version: {sys.version}")
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU count: {torch.cuda.device_count()}")
    print(f"Current GPU: {torch.cuda.current_device()}")
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
    print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
else:
    print("\n⚠️ CUDA is NOT available!")
    print("\nPossible reasons:")
    print("1. No NVIDIA GPU installed")
    print("2. NVIDIA drivers not installed")
    print("3. PyTorch installed without CUDA support")
    print("4. CUDA toolkit not installed")

    # Check if CUDA-capable PyTorch is installed
    print(f"\nPyTorch built with CUDA: {torch.version.cuda is not None}")
    if torch.version.cuda is None:
        print("👉 You need to reinstall PyTorch with CUDA support!")

print("="*50)
