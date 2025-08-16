import subprocess
import os
import tempfile
import speech_recognition as sr

def transcribe_audio(audio_path: str) -> str | None:
    """
    Convierte un archivo de audio a formato WAV mono y 16kHz,
    luego transcribe el audio usando la API de Google (speech_recognition).
    Retorna el texto transcrito o None si no se pudo reconocer.
    """

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Archivo de audio no encontrado: {audio_path}")

    # Crear archivo temporal WAV
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_wav:
        wav_path = temp_wav.name

    try:
        # Convertir con ffmpeg a 16kHz y mono
        command = [
            "ffmpeg", "-loglevel", "quiet", "-i", audio_path,
            "-ar", "16000", "-ac", "1", wav_path, "-y"
        ]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        if result.returncode != 0:
            raise RuntimeError("Error al convertir audio con ffmpeg:\n" + result.stderr.decode())

        # Transcripción con Google Speech Recognition
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)

        texto = recognizer.recognize_google(audio_data, language="es-PE")
        return texto.strip()

    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        raise RuntimeError(f"Error con el servicio de reconocimiento: {e}")
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)
