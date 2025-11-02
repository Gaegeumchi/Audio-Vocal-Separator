import streamlit as st
import base64
from pathlib import Path


def create_realtime_mixer(vocals_path, inst_path):
    """
    Create a real-time audio mixer using HTML5 Web Audio API
    Plays both tracks simultaneously with independent volume control
    """

    # Read audio files and convert to base64
    with open(vocals_path, 'rb') as f:
        vocals_b64 = base64.b64encode(f.read()).decode()

    with open(inst_path, 'rb') as f:
        inst_b64 = base64.b64encode(f.read()).decode()

    # Create HTML with embedded audio player
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                padding: 20px;
                background: transparent;
            }}
            .player-container {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 15px;
                padding: 25px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.1);
                max-width: 100%;
            }}
            .controls {{
                display: flex;
                justify-content: center;
                gap: 15px;
                margin-bottom: 25px;
            }}
            .btn {{
                background: rgba(255,255,255,0.2);
                border: 2px solid rgba(255,255,255,0.3);
                color: white;
                padding: 12px 24px;
                border-radius: 25px;
                cursor: pointer;
                font-size: 16px;
                font-weight: bold;
                transition: all 0.3s;
                backdrop-filter: blur(10px);
            }}
            .btn:hover {{
                background: rgba(255,255,255,0.3);
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            }}
            .btn.active {{
                background: rgba(255,255,255,0.4);
                border-color: rgba(255,255,255,0.5);
            }}
            .slider-group {{
                margin: 20px 0;
            }}
            .slider-label {{
                color: white;
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 8px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .volume-value {{
                background: rgba(255,255,255,0.2);
                padding: 4px 12px;
                border-radius: 12px;
                font-size: 13px;
            }}
            .slider {{
                width: 100%;
                height: 8px;
                border-radius: 5px;
                background: rgba(255,255,255,0.2);
                outline: none;
                -webkit-appearance: none;
            }}
            .slider::-webkit-slider-thumb {{
                -webkit-appearance: none;
                appearance: none;
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background: white;
                cursor: pointer;
                box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                transition: transform 0.2s;
            }}
            .slider::-webkit-slider-thumb:hover {{
                transform: scale(1.2);
            }}
            .slider::-moz-range-thumb {{
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background: white;
                cursor: pointer;
                border: none;
                box-shadow: 0 2px 8px rgba(0,0,0,0.3);
            }}
            .progress-bar {{
                width: 100%;
                height: 6px;
                background: rgba(255,255,255,0.2);
                border-radius: 3px;
                margin: 15px 0;
                position: relative;
                overflow: hidden;
            }}
            .progress-fill {{
                height: 100%;
                background: rgba(255,255,255,0.6);
                border-radius: 3px;
                width: 0%;
                transition: width 0.1s linear;
            }}
            .time-display {{
                color: rgba(255,255,255,0.8);
                font-size: 12px;
                text-align: center;
                margin-top: 5px;
            }}
            .presets {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 10px;
                margin-top: 20px;
            }}
            .preset-btn {{
                background: rgba(255,255,255,0.15);
                border: 1px solid rgba(255,255,255,0.2);
                color: white;
                padding: 10px;
                border-radius: 10px;
                cursor: pointer;
                font-size: 13px;
                transition: all 0.2s;
                text-align: center;
            }}
            .preset-btn:hover {{
                background: rgba(255,255,255,0.25);
                transform: translateY(-1px);
            }}
            .waveform {{
                display: flex;
                align-items: center;
                justify-content: center;
                height: 40px;
                gap: 3px;
                margin: 15px 0;
            }}
            .bar {{
                width: 3px;
                height: 10px;
                background: rgba(255,255,255,0.3);
                border-radius: 2px;
                animation: wave 1s ease-in-out infinite;
            }}
            @keyframes wave {{
                0%, 100% {{ height: 10px; }}
                50% {{ height: 30px; }}
            }}
            .bar:nth-child(2) {{ animation-delay: 0.1s; }}
            .bar:nth-child(3) {{ animation-delay: 0.2s; }}
            .bar:nth-child(4) {{ animation-delay: 0.3s; }}
            .bar:nth-child(5) {{ animation-delay: 0.4s; }}
            .bar:nth-child(6) {{ animation-delay: 0.3s; }}
            .bar:nth-child(7) {{ animation-delay: 0.2s; }}
            .bar:nth-child(8) {{ animation-delay: 0.1s; }}
        </style>
    </head>
    <body>
        <div class="player-container">
            <div class="controls">
                <button class="btn" id="playBtn" onclick="togglePlay()">▶️ Play</button>
                <button class="btn" id="pauseBtn" onclick="pause()" style="display:none;">⏸️ Pause</button>
                <button class="btn" onclick="stop()">⏹️ Stop</button>
            </div>

            <div class="waveform" id="waveform" style="display:none;">
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
                <div class="bar"></div>
            </div>

            <div class="progress-bar">
                <div class="progress-fill" id="progress"></div>
            </div>
            <div class="time-display" id="timeDisplay">0:00 / 0:00</div>

            <div class="slider-group">
                <div class="slider-label">
                    <span>🎤 Vocals</span>
                    <span class="volume-value" id="vocalValue">100%</span>
                </div>
                <input type="range" min="0" max="150" value="100" class="slider" id="vocalSlider">
            </div>

            <div class="slider-group">
                <div class="slider-label">
                    <span>🎸 Instrumental</span>
                    <span class="volume-value" id="instValue">100%</span>
                </div>
                <input type="range" min="0" max="150" value="100" class="slider" id="instSlider">
            </div>

            <div class="presets">
                <button class="preset-btn" onclick="setPreset(100, 100)">🎵 Original<br>100/100</button>
                <button class="preset-btn" onclick="setPreset(0, 100)">🎤 Karaoke<br>0/100</button>
                <button class="preset-btn" onclick="setPreset(100, 0)">🎙️ Acapella<br>100/0</button>
                <button class="preset-btn" onclick="setPreset(150, 80)">🔊 Boost<br>150/80</button>
            </div>
        </div>

        <script>
            // Create audio context
            const AudioContext = window.AudioContext || window.webkitAudioContext;
            const audioCtx = new AudioContext();

            // Decode base64 audio data
            const vocalsData = Uint8Array.from(atob('{vocals_b64}'), c => c.charCodeAt(0));
            const instData = Uint8Array.from(atob('{inst_b64}'), c => c.charCodeAt(0));

            let vocalsBuffer, instBuffer;
            let vocalsSource, instSource;
            let vocalsGain, instGain;
            let isPlaying = false;
            let startTime = 0;
            let pauseTime = 0;
            let duration = 0;

            // Decode audio buffers
            audioCtx.decodeAudioData(vocalsData.buffer.slice(0), buffer => {{
                vocalsBuffer = buffer;
                duration = buffer.duration;
                updateTimeDisplay();
            }});

            audioCtx.decodeAudioData(instData.buffer.slice(0), buffer => {{
                instBuffer = buffer;
            }});

            // Create gain nodes
            vocalsGain = audioCtx.createGain();
            instGain = audioCtx.createGain();
            vocalsGain.connect(audioCtx.destination);
            instGain.connect(audioCtx.destination);

            // Slider event listeners
            document.getElementById('vocalSlider').addEventListener('input', function() {{
                const value = this.value;
                vocalsGain.gain.value = value / 100;
                document.getElementById('vocalValue').textContent = value + '%';
            }});

            document.getElementById('instSlider').addEventListener('input', function() {{
                const value = this.value;
                instGain.gain.value = value / 100;
                document.getElementById('instValue').textContent = value + '%';
            }});

            function togglePlay() {{
                if (!vocalsBuffer || !instBuffer) {{
                    alert('Loading audio... please wait');
                    return;
                }}

                if (audioCtx.state === 'suspended') {{
                    audioCtx.resume();
                }}

                // Stop current playback if any
                if (vocalsSource) vocalsSource.stop();
                if (instSource) instSource.stop();

                // Create new sources
                vocalsSource = audioCtx.createBufferSource();
                instSource = audioCtx.createBufferSource();

                vocalsSource.buffer = vocalsBuffer;
                instSource.buffer = instBuffer;

                vocalsSource.connect(vocalsGain);
                instSource.connect(instGain);

                // Start playback
                const offset = pauseTime;
                vocalsSource.start(0, offset);
                instSource.start(0, offset);

                startTime = audioCtx.currentTime - offset;
                isPlaying = true;

                document.getElementById('playBtn').style.display = 'none';
                document.getElementById('pauseBtn').style.display = 'inline-block';
                document.getElementById('waveform').style.display = 'flex';

                // Update progress
                updateProgress();

                // Stop at end
                vocalsSource.onended = () => {{
                    if (isPlaying) stop();
                }};
            }}

            function pause() {{
                if (vocalsSource) vocalsSource.stop();
                if (instSource) instSource.stop();

                pauseTime = audioCtx.currentTime - startTime;
                isPlaying = false;

                document.getElementById('playBtn').style.display = 'inline-block';
                document.getElementById('pauseBtn').style.display = 'none';
                document.getElementById('waveform').style.display = 'none';
            }}

            function stop() {{
                if (vocalsSource) vocalsSource.stop();
                if (instSource) instSource.stop();

                pauseTime = 0;
                isPlaying = false;

                document.getElementById('playBtn').style.display = 'inline-block';
                document.getElementById('pauseBtn').style.display = 'none';
                document.getElementById('waveform').style.display = 'none';
                document.getElementById('progress').style.width = '0%';
                updateTimeDisplay();
            }}

            function updateProgress() {{
                if (!isPlaying) return;

                const currentTime = audioCtx.currentTime - startTime;
                const percent = (currentTime / duration) * 100;

                document.getElementById('progress').style.width = percent + '%';

                const current = formatTime(currentTime);
                const total = formatTime(duration);
                document.getElementById('timeDisplay').textContent = current + ' / ' + total;

                if (currentTime < duration) {{
                    requestAnimationFrame(updateProgress);
                }}
            }}

            function updateTimeDisplay() {{
                const total = formatTime(duration);
                document.getElementById('timeDisplay').textContent = '0:00 / ' + total;
            }}

            function formatTime(seconds) {{
                const mins = Math.floor(seconds / 60);
                const secs = Math.floor(seconds % 60);
                return mins + ':' + (secs < 10 ? '0' : '') + secs;
            }}

            function setPreset(vocal, inst) {{
                document.getElementById('vocalSlider').value = vocal;
                document.getElementById('instSlider').value = inst;
                vocalsGain.gain.value = vocal / 100;
                instGain.gain.value = inst / 100;
                document.getElementById('vocalValue').textContent = vocal + '%';
                document.getElementById('instValue').textContent = inst + '%';
            }}
        </script>
    </body>
    </html>
    """

    return html_code
