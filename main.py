import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def package_version(name):
    try:
        module = __import__(name)
        return getattr(module, "__version__", "installed")
    except ImportError:
        return None
    except OSError as error:
        return "found but broken (" + str(error)[:60] + ")"


def run_check():
    print("Sage environment check")
    print("-" * 40)
    print("Python          :", sys.version.split()[0])
    for label, name in [("scikit-learn", "sklearn"), ("joblib", "joblib"), ("vosk", "vosk"),
                        ("sounddevice", "sounddevice"), ("pyttsx3", "pyttsx3")]:
        version = package_version(name)
        if version is None:
            print(label.ljust(16) + ": MISSING  (pip install -r requirements.txt)")
        else:
            print(label.ljust(16) + ": " + str(version))

    try:
        import tkinter

        print("Tkinter         :", tkinter.TkVersion)
    except ImportError:
        print("Tkinter         : MISSING  (reinstall Python and tick tcl/tk)")

    from assistant import config
    from assistant.speech_recognition import VoiceRecognizer
    from assistant.speech_output import SpeechOutput

    print("Intent model    :", "found" if os.path.exists(config.MODEL_FILE) else "not found (it will be trained on first start)")

    recognizer = VoiceRecognizer()
    if recognizer.check():
        print("Vosk model      : found at " + recognizer.model_path)
    else:
        print("Vosk model      : " + recognizer.problem)

    speaker = SpeechOutput()
    if speaker.available:
        print("Voices          : " + str(speaker.voice_count) + " installed")
    else:
        print("Voices          : " + speaker.problem)

    try:
        import sounddevice

        devices = sounddevice.query_devices()
        inputs = [device["name"] for device in devices if device["max_input_channels"] > 0]
        if len(inputs) == 0:
            print("Microphones     : none found")
        else:
            print("Microphones     : " + str(len(inputs)) + " found, for example " + inputs[0])
    except Exception as error:
        print("Microphones     : could not list devices (" + str(error)[:60] + ")")


def train_with_splash(root, classifier):
    import threading
    import time
    import tkinter as tk

    from ml import train_model

    root.title("Sage")
    root.configure(bg="#0d1117")
    root.geometry("560x190+240+200")
    root.resizable(False, False)
    root.deiconify()
    tk.Label(root, text="Setting up Sage", bg="#0d1117", fg="#e8ebf2", font=("Segoe UI", 18, "bold")).pack(pady=(30, 8))
    tk.Label(
        root,
        text="Training the language model for this computer.\nThis only happens once and can take up to a minute.",
        bg="#0d1117",
        fg="#8b96ab",
        font=("Segoe UI", 11),
        justify="center",
    ).pack()
    root.update()

    outcome = {"done": False, "error": None}

    def work():
        try:
            train_model.train_and_save(show_output=False)
        except Exception as error:
            outcome["error"] = error
        outcome["done"] = True

    threading.Thread(target=work, daemon=True).start()
    while not outcome["done"]:
        root.update()
        time.sleep(0.05)

    for child in root.winfo_children():
        child.destroy()
    root.resizable(True, True)
    if outcome["error"] is not None:
        raise outcome["error"]
    classifier.load()
    classifier.how_loaded = "trained again because the saved files did not match this computer"


def main():
    if "--check" in sys.argv:
        run_check()
        return

    import tkinter as tk
    from tkinter import messagebox

    root = tk.Tk()
    root.withdraw()

    missing = []
    for name in ["joblib", "sklearn"]:
        try:
            __import__(name)
        except ImportError:
            missing.append(name)
    if len(missing) > 0:
        messagebox.showerror(
            "Sage",
            "These packages are missing: " + ", ".join(missing) + "\n\nOpen a terminal in the project folder and run:\npip install -r requirements.txt",
        )
        return

    from assistant.command_handler import CommandHandler
    from assistant.intent_classifier import IntentClassifier
    from assistant.notes_manager import NotesManager
    from assistant.reminder_manager import ReminderManager
    from assistant.settings import Settings
    from assistant.speech_output import SpeechOutput
    from assistant.speech_recognition import VoiceRecognizer
    from ui.dashboard import Dashboard

    settings = Settings()
    classifier = IntentClassifier(settings.get("threshold"))
    if not classifier.try_load():
        try:
            train_with_splash(root, classifier)
        except Exception as error:
            root.withdraw()
            messagebox.showerror("Sage", "The intent classifier could not be loaded or trained:\n\n" + str(error))
            return

    notes = NotesManager()
    reminders = ReminderManager()
    handler = CommandHandler(classifier, notes, reminders)
    speaker = SpeechOutput(settings.get("voice_rate"), settings.get("voice_volume"))
    recognizer = VoiceRecognizer()

    root.deiconify()
    Dashboard(root, handler, classifier, speaker, recognizer, settings, notes, reminders)
    root.mainloop()


if __name__ == "__main__":
    main()
