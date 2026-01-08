
import speech_recognition as sr
import pyttsx3
import cv2
import threading
import time
from datetime import datetime

# Inizializza riconoscitore e sintesi vocale
recognizer = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Velocità di lettura
engine.setProperty('volume', 0.9)  # Volume

webcam_active = False
cap = None


def speak(text):
    """Fa parlare l'assistente"""
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Errore nella sintesi vocale: {e}")


def listen(timeout=5):
    """Ascolta il microfono e riconosce la voce"""
    try:
        with sr.Microphone() as source:
            print("🎤 In ascolto...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=timeout)

            query = recognizer.recognize_google(audio, language="it-IT")
            print(f"➡️ Hai detto: {query}")
            return query.lower()
    except sr.UnknownValueError:
        print("❌ Non ho capito")
        return None
    except sr.RequestError as e:
        print(f"❌ Errore di connessione: {e}")
        speak("Problema di connessione internet")
        return None
    except Exception as e:
        print(f"❌ Errore: {e}")
        return None


def open_webcam():
    """Accende la webcam in un thread separato"""
    global cap, webcam_active
    if webcam_active:
        speak("La webcam è già accesa")
        return
    
    def webcam_thread():
        global cap, webcam_active
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            speak("Webcam accesa")
            webcam_active = True
            frame_count = 0
            while webcam_active:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Mostra FPS
                frame_count += 1
                cv2.putText(frame, f"FPS: {frame_count}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow("Webcam - Premi 'Q' per chiudere", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    close_webcam()
        else:
            speak("Non riesco ad accendere la webcam")
    
    thread = threading.Thread(target=webcam_thread, daemon=True)
    thread.start()


def close_webcam():
    """Spegne la webcam"""
    global cap, webcam_active
    if webcam_active:
        webcam_active = False
        if cap:
            cap.release()
        cv2.destroyAllWindows()
        speak("Webcam spenta")
    else:
        speak("La webcam non è accesa")


def get_time():
    """Restituisce l'orario corrente"""
    now = datetime.now()
    return now.strftime("%H:%M")


def get_date():
    """Restituisce la data corrente"""
    now = datetime.now()
    return now.strftime("%d/%m/%Y")


def process_command(query):
    """Processa i comandi vocali"""
    
    if not query:
        return
    
    # Saluti
    if any(word in query for word in ["ciao", "hello", "salve"]):
        speak("Ciao! Come posso aiutarti?")
    
    elif any(word in query for word in ["come ti chiami", "chi sei"]):
        speak("Mi chiamo Assistente Virtuale, sono qui per aiutarti.")
    
    elif any(word in query for word in ["come stai", "stai bene"]):
        speak("Sto benissimo, grazie per aver chiesto!")
    
    # Orario e data
    elif "che ora è" in query or "orario" in query:
        time_str = get_time()
        speak(f"Sono le {time_str}")
        print(f"🕐 Ora: {time_str}")
    
    
    elif "che data è" in query or "data" in query:
        date_str = get_date()
        speak(f"Oggi è il {date_str}")
        print(f"📅 Data: {date_str}")
    
    # Webcam
    elif "accendi la webcam" in query or "apri webcam" in query:
        open_webcam()
    
    elif "spegni la webcam" in query or "chiudi webcam" in query:
        close_webcam()
    
    # Uscita
    elif any(word in query for word in ["arrivederci", "esci", "bye", "ciao", "goodbye"]):
        speak("Arrivederci! A presto!")
        return False
    
    else:
        speak("Mi dispiace, non ho capito questo comando.")
    
    return True


def main():
    """Funzione principale"""
    print("🤖 Assistente Vocale Avviato!")
    print("Comandi disponibili:")
    print("- 'Come ti chiami?'")
    print("- 'Come stai?'")
    print("- 'Che ora è?'")
    print("- 'Che data è?'")
    print("- 'Accendi la webcam'")
    print("- 'Spegni la webcam'")
    print("- 'Arrivederci' per uscire")
    print("-" * 40)
    
    speak("Ciao! Sono il tuo assistente virtuale. Dimmi un comando.")
    
    while True:
        try:
            query = listen()
            if process_command(query) is False:
                break
            time.sleep(1)  # Pausa tra i comandi
        except KeyboardInterrupt:
            speak("Assistente interrotto")
            break
        except Exception as e:
            print(f"Errore: {e}")
            continue


if __name__ == "__main__":
    try:
        main()
    finally:
        if webcam_active:
            close_webcam()
        print("✅ Assistente chiuso")