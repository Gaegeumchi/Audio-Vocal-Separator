import numpy as np
import soundfile as sf
from pathlib import Path
import torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
from scipy import signal
import warnings
warnings.filterwarnings('ignore')


class AudioSeparator:
    def __init__(self):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = None

    def enhance_vocals(self, vocals, sr, strength=1.0):
        """
        Enhance vocal quality with better resonance and presence

        Args:
            vocals: Audio array
            sr: Sample rate
            strength: Enhancement multiplier (0.0-2.0). 0=off, 1.0=normal, 2.0=maximum
        """
        if strength == 0:
            return vocals

        # Preserve original stereo width if stereo
        is_stereo = len(vocals.shape) > 1 and vocals.shape[1] == 2

        # Apply high-shelf boost for presence and air (8kHz-12kHz for clarity and sparkle)
        sos_high = signal.butter(2, 8000, 'hp', fs=sr, output='sos')
        high_freq = signal.sosfilt(sos_high, vocals, axis=0)

        # High frequency boost - now more powerful (30% base, scaled by strength)
        high_boost = 0.30 * strength
        vocals_enhanced = vocals + (high_freq * high_boost)

        # Apply mid-range boost for body and resonance (200Hz - 3kHz)
        # This is where vocal warmth and presence lives
        sos_mid = signal.butter(2, [200, 3000], 'bp', fs=sr, output='sos')
        mid_freq = signal.sosfilt(sos_mid, vocals, axis=0)

        # Mid frequency boost - more powerful (25% base, scaled by strength)
        mid_boost = 0.25 * strength
        vocals_enhanced = vocals_enhanced + (mid_freq * mid_boost)

        # Apply low-mid boost for depth and body (80Hz - 400Hz)
        # Adds chest resonance and fullness
        sos_lowmid = signal.butter(2, [80, 400], 'bp', fs=sr, output='sos')
        lowmid_freq = signal.sosfilt(sos_lowmid, vocals, axis=0)

        # Low-mid boost for warmth (15% base, scaled by strength)
        lowmid_boost = 0.15 * strength
        vocals_enhanced = vocals_enhanced + (lowmid_freq * lowmid_boost)

        # RMS-based normalization (preserves dynamics better than peak normalization)
        rms = np.sqrt(np.mean(vocals_enhanced**2))
        if rms > 0:
            # Target RMS varies with strength: higher strength = louder output
            target_rms = 0.1 * (1.0 + (strength - 1.0) * 0.3)  # Range: 0.1 to 0.13
            vocals_enhanced = vocals_enhanced * (target_rms / rms)

        # Soft clipping to prevent harsh peaks while maintaining loudness
        # More aggressive clipping with higher strength for more presence
        clip_drive = 1.2 + (strength - 1.0) * 0.4  # Range: 1.2 to 1.6
        vocals_enhanced = np.tanh(vocals_enhanced * clip_drive) * 0.85

        return vocals_enhanced

    def load_model(self, progress_callback=None):
        """Load the Demucs model for high-quality separation"""
        device_name = self.device.upper()

        if progress_callback:
            progress_callback(0.05, f"Initializing AI model (downloading if first time - ~80MB)...")

        # Using htdemucs_ft (fine-tuned) for best quality
        self.model = get_model('htdemucs_ft')

        if progress_callback:
            progress_callback(0.15, f"Loading model to {device_name}...")

        self.model.to(self.device)

        if progress_callback:
            progress_callback(0.25, f"Model ready on {device_name}!")

    def separate_with_inst(self, original_path, inst_path, output_dir, progress_callback=None, enhancement_strength=1.0):
        """
        Separate vocals by subtracting instrumental from original
        Original - Inst = Vocals
        """
        if progress_callback:
            progress_callback(0.1, "Reading audio files...")

        # Load audio files
        original, sr_orig = sf.read(original_path)
        inst, sr_inst = sf.read(inst_path)

        if progress_callback:
            progress_callback(0.3, "Processing audio...")

        # Ensure same sample rate
        if sr_orig != sr_inst:
            raise ValueError(f"Sample rates don't match: {sr_orig} vs {sr_inst}")

        # Convert to mono if stereo (for easier processing)
        if len(original.shape) > 1:
            original_mono = original
        else:
            original_mono = original.reshape(-1, 1)

        if len(inst.shape) > 1:
            inst_mono = inst
        else:
            inst_mono = inst.reshape(-1, 1)

        # Ensure same length
        min_length = min(len(original_mono), len(inst_mono))
        original_mono = original_mono[:min_length]
        inst_mono = inst_mono[:min_length]

        if progress_callback:
            progress_callback(0.6, "Extracting vocals...")

        # Subtract instrumental from original to get vocals
        vocals = original_mono - inst_mono

        if progress_callback:
            if enhancement_strength > 0:
                progress_callback(0.7, f"Enhancing vocal quality and resonance (strength: {int(enhancement_strength*100)}%)...")
            else:
                progress_callback(0.7, "Skipping enhancement (strength: 0%)...")

        # Apply vocal enhancement for better resonance
        vocals = self.enhance_vocals(vocals, sr_orig, strength=enhancement_strength)

        if progress_callback:
            progress_callback(0.8, "Saving files...")

        # Save outputs
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)

        vocals_path = output_dir / "vocals.wav"
        inst_output_path = output_dir / "instrumental.wav"

        sf.write(vocals_path, vocals, sr_orig)
        sf.write(inst_output_path, inst_mono, sr_inst)

        if progress_callback:
            progress_callback(1.0, "Complete!")

        return str(vocals_path), str(inst_output_path)

    def separate_with_ai(self, audio_path, output_dir, progress_callback=None, enhancement_strength=1.0):
        """
        High-quality AI-based separation using Demucs
        """
        device_name = self.device.upper()

        if self.model is None:
            if progress_callback:
                progress_callback(0.0, "Loading AI model...")
            self.load_model(progress_callback)

        if progress_callback:
            progress_callback(0.30, "Reading audio file...")

        # Load audio
        audio, sr = sf.read(audio_path)

        # Convert to torch tensor
        if len(audio.shape) == 1:
            # Mono to stereo
            audio = np.stack([audio, audio], axis=1)

        if progress_callback:
            progress_callback(0.35, f"Preparing audio tensor for {device_name}...")

        audio_tensor = torch.from_numpy(audio.T).float().unsqueeze(0).to(self.device)

        if progress_callback:
            time_estimate = "1-5 minutes" if self.device == "cpu" else "30 seconds to 2 minutes"
            progress_callback(0.40, f"AI separation using {device_name} ({time_estimate})...")

        # Apply model
        with torch.no_grad():
            sources = apply_model(
                self.model,
                audio_tensor,
                device=self.device,
                shifts=1,
                split=True,
                overlap=0.25,
                progress=False
            )

        if progress_callback:
            progress_callback(0.85, "Extracting audio stems...")

        # Demucs outputs: drums, bass, other, vocals
        sources = sources.cpu().numpy()[0]

        # Extract vocals (index 3) and create instrumental
        vocals = sources[3].T
        drums = sources[0].T
        bass = sources[1].T
        other = sources[2].T

        # Instrumental = everything except vocals
        instrumental = drums + bass + other

        if progress_callback:
            if enhancement_strength > 0:
                progress_callback(0.88, f"Enhancing vocal quality and resonance (strength: {int(enhancement_strength*100)}%)...")
            else:
                progress_callback(0.88, "Skipping enhancement (strength: 0%)...")

        # Apply vocal enhancement for better resonance
        vocals = self.enhance_vocals(vocals, sr, strength=enhancement_strength)

        if progress_callback:
            progress_callback(0.90, "Normalizing instrumental...")

        # Normalize instrumental with RMS method
        inst_rms = np.sqrt(np.mean(instrumental**2))
        if inst_rms > 0:
            target_rms = 0.1
            instrumental = instrumental * (target_rms / inst_rms)

        # Soft clipping for instrumental
        instrumental = np.tanh(instrumental * 1.2) * 0.85

        if progress_callback:
            progress_callback(0.95, "Saving output files...")

        # Save outputs
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)

        vocals_path = output_dir / "vocals.wav"
        inst_path = output_dir / "instrumental.wav"

        sf.write(vocals_path, vocals, sr)
        sf.write(inst_path, instrumental, sr)

        if progress_callback:
            progress_callback(1.0, "Complete!")

        return str(vocals_path), str(inst_path)
