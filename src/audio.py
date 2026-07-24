"""
src/audio.py — Microphone recording and audio playback utilities.
"""

import io
import os
import tempfile
import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav
from config import SAMPLE_RATE, CHANNELS, RECORD_DTYPE


def record_audio(duration_s: int = 5) -> str:
    """
    Record from the default microphone for `duration_s` seconds.
    Returns the path to a temporary WAV file.
    """
    print(f"\n🎤  Recording for {duration_s}s… (speak now!)")
    audio = sd.rec(
        int(duration_s * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype=RECORD_DTYPE,
    )
    sd.wait()  # Block until recording is complete
    print("⏹  Recording stopped.")

    # Write to a temporary WAV file
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wav.write(tmp.name, SAMPLE_RATE, audio)
    return tmp.name


def record_until_silence(silence_duration_limit: float = 1.3, silence_threshold: float = None) -> tuple[str, float]:
    """
    Listens and stops recording automatically once the user speaks and then remains silent.
    If silence_threshold is not provided, runs a brief 0.5s calibration step.
    Returns (wav_file_path, silence_threshold).
    """
    import time
    import sounddevice as sd
    import numpy as np
    import tempfile
    import scipy.io.wavfile as wav

    sample_rate = 16000
    chunk_duration = 0.1
    chunk_samples = int(sample_rate * chunk_duration)
    
    audio_chunks = []
    has_spoken = False
    silence_start_time = None
    
    # Connect input stream
    stream = sd.InputStream(samplerate=sample_rate, channels=1, dtype='int16')
    with stream:
        if silence_threshold is None:
            print("\n🎤 Calibrating environment...")
            # Step 1: Calibrate noise floor for 0.5 seconds (5 chunks)
            noise_levels = []
            for _ in range(5):
                data, _ = stream.read(chunk_samples)
                audio_chunks.append(data)
                rms = np.sqrt(np.mean(data.astype(np.float32) ** 2)) / 32767.0
                noise_levels.append(rms)
            
            # Threshold: 1.5x of ambient noise peak, or at least 0.008 to prevent hyper-sensitivity
            ambient_peak = max(noise_levels) if noise_levels else 0.005
            silence_threshold = max(ambient_peak * 1.5, 0.008)
            print(f"🎙️ Calibration complete. Ready to speak. (Threshold: {silence_threshold:.4f})")
        else:
            print(f"🎙️ Listening instantly... (Using cached Threshold: {silence_threshold:.4f})")
        
        # Step 2: Continuous recording
        start_listening_time = time.time()
        while True:
            data, _ = stream.read(chunk_samples)
            audio_chunks.append(data)
            
            rms = np.sqrt(np.mean(data.astype(np.float32) ** 2)) / 32767.0
            
            if rms > silence_threshold:
                if not has_spoken:
                    print("🎙️ Speech detected...")
                    has_spoken = True
                silence_start_time = None
            else:
                if has_spoken:
                    if silence_start_time is None:
                        silence_start_time = time.time()
                    elif time.time() - silence_start_time >= silence_duration_limit:
                        print("⏹ Stopped speaking.")
                        break
            
            # Wait timeout if user doesn't start speaking for 7s
            if not has_spoken and (time.time() - start_listening_time) > 7.0:
                print("⏹ Timeout (no speech detected).")
                break
                
            # Loop protection (maximum 40 seconds)
            if (time.time() - start_listening_time) > 40.0:
                print("⏹ Timeout (max duration reached).")
                break

    full_audio = np.concatenate(audio_chunks, axis=0)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wav.write(tmp.name, sample_rate, full_audio)
    return tmp.name, silence_threshold


def play_audio(audio_bytes: bytes) -> None:
    """
    Play raw audio bytes (MP3 from ElevenLabs) through the default speaker.
    Decodes MP3 using scipy-compatible approach via numpy.
    Falls back gracefully if playback fails.
    """
    try:
        # ElevenLabs returns MP3 — write to tmp file and play via sounddevice
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp.write(audio_bytes)
        tmp.flush()
        tmp.close()
        _play_mp3_file(tmp.name)
    except Exception as e:
        print(f"⚠️  Audio playback error: {e}")
    finally:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass


def _play_mp3_file(path: str) -> None:
    """Play an MP3 file through sounddevice (cross-platform)."""
    try:
        import subprocess
        import sys

        if sys.platform == "win32":
            # Use Windows built-in media player via PowerShell
            # We wait dynamically for the audio's natural duration to block until it finishes speaking.
            subprocess.run(
                [
                    "powershell",
                    "-Command",
                    f"Add-Type -AssemblyName presentationCore; "
                    f"$mp = New-Object System.Windows.Media.MediaPlayer; "
                    f"$mp.Open([uri]'{path}'); "
                    f"$mp.Play(); "
                    f"$timeout = 0; "
                    f"while (-not $mp.NaturalDuration.HasTimeSpan -and $timeout -lt 40) {{ "
                    f"  Start-Sleep -m 100; "
                    f"  $timeout++; "
                    f"}}; "
                    f"if ($mp.NaturalDuration.HasTimeSpan) {{ "
                    f"  Start-Sleep -s ($mp.NaturalDuration.TimeSpan.TotalSeconds + 0.5); "
                    f"}} else {{ "
                    f"  Start-Sleep -s 5; "
                    f"}}",
                ],
                timeout=45,
                capture_output=True,
            )
        elif sys.platform == "darwin":
            subprocess.run(["afplay", path], check=True)
        else:
            subprocess.run(["mpg123", "-q", path], check=True)
    except Exception:
        # Last resort: try playsound if installed
        try:
            from playsound import playsound  # type: ignore
            playsound(path)
        except Exception as e2:
            print(f"⚠️  Could not play audio ({e2}). Response text is shown above.")
