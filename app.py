import streamlit as st
from pathlib import Path
import tempfile
import os
import torch
import numpy as np
import soundfile as sf
from audio_separator import AudioSeparator
from mixer_component import create_realtime_mixer
import streamlit.components.v1 as components


def main():
    st.set_page_config(
        page_title="Audio Vocal Separator",
        page_icon="🎵",
        layout="wide"
    )

    st.title("🎵 High-Quality Audio Vocal Separator")
    st.markdown("---")

    # Initialize session state
    if 'separator' not in st.session_state:
        st.session_state.separator = AudioSeparator()

    # Sidebar for options
    st.sidebar.header("Separation Options")

    # Display device info
    device = 'CUDA (GPU)' if torch.cuda.is_available() else 'CPU'
    device_color = '🟢' if torch.cuda.is_available() else '🟡'
    st.sidebar.markdown(f"**Device:** {device_color} {device}")
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        st.sidebar.caption(f"GPU: {gpu_name}")
    else:
        st.sidebar.caption("⚠️ GPU not detected - processing will be slower")

    st.sidebar.markdown("---")

    use_inst = st.sidebar.checkbox(
        "Use Instrumental Version",
        help="If you have the instrumental version of the song, enable this for faster and more accurate vocal extraction"
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Vocal Enhancement")

    enhancement_strength = st.sidebar.slider(
        "Enhancement Strength",
        min_value=0,
        max_value=200,
        value=100,
        step=10,
        help="Control the strength of vocal enhancement (resonance, clarity, presence). 0=Off, 100=Normal, 200=Maximum"
    )

    st.sidebar.caption(f"Current: {enhancement_strength}%")
    if enhancement_strength == 0:
        st.sidebar.info("ℹ️ Enhancement disabled - raw output")
    elif enhancement_strength < 80:
        st.sidebar.info("ℹ️ Subtle enhancement")
    elif enhancement_strength <= 120:
        st.sidebar.info("ℹ️ Balanced enhancement (recommended)")
    else:
        st.sidebar.warning("⚠️ Strong enhancement - may sound processed")

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    ### How it works:

    **Default Mode (AI Separation):**
    - Uses high-quality Demucs AI model
    - Separates vocals and instrumental automatically
    - Best for when you only have the original audio

    **Inst Mode:**
    - Uses instrumental subtraction method
    - Original - Instrumental = Vocals
    - Faster and more accurate when inst is available
    """)

    # Main content area
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("📁 Upload Audio Files")

        # Original audio upload
        original_file = st.file_uploader(
            "Upload Original Audio",
            type=['mp3', 'wav', 'flac', 'ogg', 'm4a'],
            help="Upload the original song with vocals"
        )

        # Conditional instrumental upload
        inst_file = None
        if use_inst:
            inst_file = st.file_uploader(
                "Upload Instrumental Version",
                type=['mp3', 'wav', 'flac', 'ogg', 'm4a'],
                help="Upload the instrumental version (without vocals)"
            )

    with col2:
        st.subheader("ℹ️ File Information")
        if original_file:
            st.success(f"Original: {original_file.name}")
            st.text(f"Size: {original_file.size / (1024*1024):.2f} MB")

        if use_inst and inst_file:
            st.success(f"Instrumental: {inst_file.name}")
            st.text(f"Size: {inst_file.size / (1024*1024):.2f} MB")

    st.markdown("---")

    # Process button
    if original_file:
        can_process = True
        if use_inst and not inst_file:
            can_process = False
            st.warning("⚠️ Please upload the instrumental version to use inst mode")

        if can_process:
            # Info message for first-time AI mode users
            if not use_inst:
                st.info("ℹ️ First time using AI mode? The app will download the AI model (~80MB) - this only happens once and may take 1-2 minutes.")

            if st.button("🚀 Start Separation", type="primary", use_container_width=True):
                process_audio(original_file, inst_file, use_inst, enhancement_strength)


def process_audio(original_file, inst_file, use_inst, enhancement_strength):
    """Process the audio files and display progress"""

    # Create progress placeholders
    progress_bar = st.progress(0)
    status_text = st.empty()

    def update_progress(progress, message):
        """Callback function to update progress"""
        progress_bar.progress(progress)
        status_text.text(f"Progress: {int(progress * 100)}% - {message}")

    try:
        # Create temporary directory for processing
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Save uploaded file(s)
            status_text.text("Saving uploaded files...")
            original_path = temp_path / f"original{Path(original_file.name).suffix}"
            with open(original_path, 'wb') as f:
                f.write(original_file.read())

            # Output directory
            output_dir = temp_path / "output"
            output_dir.mkdir(exist_ok=True)

            separator = st.session_state.separator

            # Convert enhancement strength from percentage (0-200) to multiplier (0.0-2.0)
            enhancement_multiplier = enhancement_strength / 100.0

            if use_inst and inst_file:
                # Inst-based separation
                status_text.text("Using instrumental subtraction method...")

                inst_path = temp_path / f"inst{Path(inst_file.name).suffix}"
                with open(inst_path, 'wb') as f:
                    f.write(inst_file.read())

                vocals_path, inst_output_path = separator.separate_with_inst(
                    original_path,
                    inst_path,
                    output_dir,
                    progress_callback=update_progress,
                    enhancement_strength=enhancement_multiplier
                )
            else:
                # AI-based separation
                status_text.text("Using high-quality AI separation...")

                vocals_path, inst_output_path = separator.separate_with_ai(
                    original_path,
                    output_dir,
                    progress_callback=update_progress,
                    enhancement_strength=enhancement_multiplier
                )

            # Success message
            st.success("✅ Separation complete!")

            # Download buttons
            st.markdown("### 📥 Download Results")

            col1, col2 = st.columns(2)

            with col1:
                with open(vocals_path, 'rb') as f:
                    st.download_button(
                        label="⬇️ Download Vocals",
                        data=f.read(),
                        file_name="vocals.wav",
                        mime="audio/wav",
                        use_container_width=True
                    )

            with col2:
                with open(inst_output_path, 'rb') as f:
                    st.download_button(
                        label="⬇️ Download Instrumental",
                        data=f.read(),
                        file_name="instrumental.wav",
                        mime="audio/wav",
                        use_container_width=True
                    )

            # Audio preview
            st.markdown("### 🎧 Individual Track Preview")
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Vocals Only:**")
                st.audio(vocals_path)

            with col2:
                st.markdown("**Instrumental Only:**")
                st.audio(inst_output_path)

            st.markdown("---")

            # Real-time Streaming Mixer
            st.markdown("### 🎚️ Real-Time Streaming Mixer")
            st.caption("🎧 Adjust volumes in real-time while playing - no refresh needed!")

            # Create the real-time mixer HTML
            mixer_html = create_realtime_mixer(vocals_path, inst_output_path)

            # Display the mixer
            components.html(mixer_html, height=550, scrolling=False)

            st.markdown("---")
            st.info("💡 **Tip**: Move the sliders while playing to hear changes instantly. No need to stop or refresh!")

    except Exception as e:
        st.error(f"❌ Error during separation: {str(e)}")
        st.exception(e)


if __name__ == "__main__":
    main()
