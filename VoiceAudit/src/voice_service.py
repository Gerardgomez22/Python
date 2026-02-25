import speech_recognition as sr
import time

class VoiceService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

    def escuchar(self):
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source)
        try:
            inicio = time.time()
            res = self.recognizer.recognize_google(audio, language="es-ES", show_all=True)
            latencia = f"{round(time.time() - inicio, 2)}s"
            if not res or 'alternative' not in res: return None
            best = res['alternative'][0]
            return {
                "texto": best['transcript'].lower(),
                "confianza": best.get('confidence', 0.0),
                "latencia": latencia
            }
        except:
            return None