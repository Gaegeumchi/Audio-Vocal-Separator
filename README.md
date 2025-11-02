# 🎵 High-Quality Audio Vocal Separator

A powerful audio vocal separation tool with two modes: AI-based separation and instrumental subtraction.

## Features

- **High-Quality AI Separation**: Uses Demucs AI model for professional-grade vocal/instrumental separation
- **Instrumental Subtraction Mode**: Fast and accurate when you have the instrumental version
- **Adjustable Vocal Enhancement**: Control enhancement strength (0-200%) with real-time slider
  - High-frequency boost for clarity and air
  - Mid-range boost for body and presence
  - Low-mid boost for depth and warmth
- **Real-Time Streaming Mixer**: True live audio mixing with zero latency
  - Adjust volumes **while playing** - instant response
  - No refresh or file regeneration needed
  - Independent volume controls (0-150%) for vocals and instrumental
  - Quick presets: Original, Karaoke, Acapella, Vocal Boost
  - Beautiful animated waveform visualizer
  - Progress bar and time display
- **Real-time Progress**: See percentage-based progress during processing
- **GPU Acceleration**: Automatic CUDA support for 3-5x faster processing
- **User-Friendly UI**: Built with Streamlit for easy interaction
- **Multiple Format Support**: Supports MP3, WAV, FLAC, OGG, M4A

## Installation

### Prerequisites
- Python 3.10 (recommended) or 3.9
- NVIDIA GPU with CUDA support (optional but highly recommended for speed)
- Git (optional)

### Quick Setup (Recommended for GPU users)

**Windows:**
```bash
cd c:\python\mumu
install_gpu.bat
```

This will:
1. Install PyTorch with CUDA 12.1 support
2. Install all other dependencies
3. Verify GPU detection

**Manual Installation:**

1. **Navigate to the project directory**:
   ```bash
   cd c:\python\mumu
   ```

2. **Install PyTorch with CUDA support** (for GPU acceleration):
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

   Or for CPU-only (slower):
   ```bash
   pip install torch torchvision torchaudio
   ```

3. **Install other dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify GPU detection** (optional):
   ```bash
   python check_gpu.py
   ```
   You should see "CUDA available: True" and your GPU name.

5. **Run the application**:
   ```bash
   streamlit run app.py
   ```

6. **Access the app**:
   - The app will automatically open in your default browser
   - If not, navigate to `http://localhost:8501`
   - Check the sidebar to confirm GPU detection (green indicator)

## Usage

### Mode 1: AI-Based Separation (Default)
1. Upload your audio file
2. Click "Start Separation"
3. Wait for processing (progress shown in real-time)
4. Download the separated vocals and instrumental

### Mode 2: Instrumental Subtraction
1. Check "Use Instrumental Version" in the sidebar
2. Upload the original audio file (with vocals)
3. Upload the instrumental version (without vocals)
4. Click "Start Separation"
5. The app will subtract the instrumental to extract clean vocals
6. Download the results

### Real-Time Streaming Mixer
After separation, use the live mixer to create custom blends:

1. **Press Play** to start playback
2. **Move sliders while playing** to adjust levels in real-time:
   - 🎤 Vocal Level: 0-150%
   - 🎸 Instrumental Level: 0-150%
3. **Hear changes instantly** - no lag, no refresh needed

**Quick Presets** (click anytime):
- **🎵 Original (100/100)**: Perfect balance
- **🎤 Karaoke (0/100)**: Instrumental only
- **🎙️ Acapella (100/0)**: Vocals only
- **🔊 Vocal Boost (150/80)**: Emphasized vocals

**Features**:
- ✨ Zero-latency volume adjustment
- 🎨 Animated waveform visualizer
- ⏯️ Play/Pause/Stop controls
- 📊 Progress bar with time display
- 🎚️ Smooth, continuous mixing

## How It Works

### AI Mode
- Uses the Demucs "htdemucs_ft" model (fine-tuned for best quality)
- Separates audio into 4 stems: vocals, drums, bass, other
- Combines drums + bass + other to create instrumental
- Better than Spleeter in quality

### Inst Mode
- Formula: `Original - Instrumental = Vocals`
- Faster processing
- More accurate when high-quality instrumental is available
- No AI model required

## File Structure

```
mumu/
├── app.py                  # Main Streamlit application
├── audio_separator.py      # Audio processing logic
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── plan.md                # Project plan
```

## Dependencies

- **streamlit**: Web UI framework
- **demucs**: High-quality audio source separation
- **pydub**: Audio manipulation
- **soundfile**: Audio file I/O
- **torch**: Deep learning framework
- **numpy**: Numerical computing

## Performance Notes

- **AI Mode**: Takes 1-5 minutes depending on audio length and hardware
- **Inst Mode**: Takes 5-30 seconds depending on audio length
- **GPU Support**: Automatically uses GPU if available for faster AI processing
- **Memory**: Requires ~2-4GB RAM for typical songs

## Tips

1. Use **Inst Mode** when you have the official instrumental version for best results
2. Use **AI Mode** when you only have the original audio
3. WAV and FLAC formats provide better quality than MP3
4. Longer audio files take more time to process
5. GPU acceleration significantly speeds up AI mode

## Troubleshooting

### Installation Issues
- If torch installation fails, install it separately:
  ```bash
  pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
  ```

### Memory Errors
- Close other applications to free up RAM
- Process shorter audio segments

### Slow Processing
- Enable GPU support for faster AI processing
- Use Inst Mode when possible

## License

This project uses the Demucs model which is released under MIT License.

## Credits

- **Demucs**: Facebook Research - https://github.com/facebookresearch/demucs
- **Streamlit**: For the amazing web framework
