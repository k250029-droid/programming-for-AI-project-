# Sage: an offline voice assistant for student productivity

Sage listens to a spoken English command, works out what you want with a small machine learning model, does the task, and answers on screen and out loud. Speech recognition, intent classification and speech output all run on your own computer. There is no cloud service, no API key and no paid account.

Programming for AI project, BAI-3B, National University of Computer and Emerging Sciences, Karachi Campus.
Group members: 25K-0029 Abdul Farid, 25K-0096 Taimoor Ali.

![The assistant page](assets/screenshots/01-assistant.png)

## Contents

1. [What it can do](#what-it-can-do)
2. [How it works](#how-it-works)
3. [Quick start (Windows)](#quick-start-windows)
4. [Supported commands](#supported-commands)
5. [Project structure](#project-structure)
6. [The machine learning part](#the-machine-learning-part)
7. [Evaluation results](#evaluation-results)
8. [Testing](#testing)
9. [Screenshots](#screenshots)
10. [Settings, data and privacy](#settings-data-and-privacy)
11. [Troubleshooting](#troubleshooting)
12. [Limitations](#limitations)
13. [Future improvements](#future-improvements)
14. [References](#references)

## What it can do

| Area | What you get |
| --- | --- |
| Voice input | Tap the microphone, speak, and watch your words appear live while you talk. Typing works too, so the app is fully usable without a microphone. |
| Understanding | A TF-IDF and logistic regression model trained on 2,172 example phrases picks one of 21 intents. If it is not sure, it says so instead of guessing. |
| Tasks | Time and date, five approved websites, notes, a safe calculator, study and productivity tips, 36 explained concepts, and study reminders. |
| Voice output | Replies are spoken with the voices already installed on your computer (pyttsx3). Speed and volume are adjustable. |
| Dashboard | Dark interface with a status indicator (Idle, Listening, Processing, Speaking), a live level meter, a chat view that shows the predicted intent and confidence for every reply, command history, quick suggestions and a model evaluation page. |

Everything on the screen does something. Nothing is a placeholder.

## How it works

```
Microphone
   |   16 kHz audio in short blocks (sounddevice)
   v
Vosk speech recognition  ->  text such as "what time is it"
   |
   v
Text cleaning            ->  lower case, symbols to words, numbers to a "num" placeholder
   |
   v
TF-IDF features          ->  one row of 8,538 numbers per command
   |
   v
Logistic regression      ->  a probability for each of the 21 intents
   |
   v
Confidence check         ->  below the threshold (40% by default) means "unknown"
   |
   v
Intent router            ->  one Python function per intent
   |
   v
Reply text               ->  shown in the chat and spoken with pyttsx3
```

The machine learning model decides the intent. Small rule-based helpers then pull out the details of the request: which website, what the note says, which note number. That split is deliberate. A classifier is good at "what does the user want", and simple rules are enough for "which of five websites".

Four threads keep the window responsive. The Tkinter thread draws the interface. A listening thread reads the microphone. A speaking thread talks. A loading thread starts Vosk and retrains the model. Threads never touch the window directly. They put events in a queue, and the window reads the queue every 60 milliseconds.

## Quick start (Windows)

You need Python 3.9 or newer (64-bit) with Tkinter, which the python.org installer includes. The project was written for Windows. It was tested on Python 3.12 under Linux, see [Testing](#testing) for exactly what that covers.

**1. Install the packages.** Open Command Prompt in the project folder:

```
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**2. Download the Vosk speech model (manual step).** The model is about 40 MB and is not included.

1. Open https://alphacephei.com/vosk/models
2. Download `vosk-model-small-en-us-0.15.zip`
3. Extract it into the `models` folder. You should end up with `models\vosk-model-small-en-us-0.15\am`, `...\conf`, `...\graph` and `...\ivector`.

The app finds the model by itself, even if the zip created an extra nested folder. After the first download everything works without internet.

**3. Check the setup.**

```
python main.py --check
```

This prints which packages are installed, whether the Vosk model and voices were found, and how many microphones Windows reports.

**4. Run it.**

```
python main.py
```

If the saved model does not match your scikit-learn version, a "Setting up Sage" window appears and trains a new one first. That happens once and takes from a few seconds up to a minute. After that the speech model loads in the background, which takes a few seconds more. While the model loads, the microphone button is dim and says "Loading speech model". When speech recognition is ready it turns bright teal and says "Tap to speak". If it stays grey and says "Voice input unavailable", open the Settings page: it says exactly what is missing.

Other commands:

| Task | Command |
| --- | --- |
| Train the model again and print every metric | `python ml/train_model.py` |
| Run all tests | `python -m unittest discover -s tests` |
| Measure task success and response time | `python ml/evaluate_system.py` |
| Record test clips and measure word error rate (needs a microphone and the Vosk model) | `python ml/speech_evaluation.py record` then `python ml/speech_evaluation.py evaluate` |

To put it on GitHub: `git init`, `git add .`, `git commit -m "Voice assistant"`. The `.gitignore` keeps your notes, reminders, settings and the Vosk model out of the repository.

## Supported commands

You can say them or type them. Capital letters and punctuation do not matter.

| Area | Examples | What happens |
| --- | --- | --- |
| Greetings | "Hello", "Hi", "Good morning", "How are you?" | A friendly reply. |
| Time and date | "What time is it?", "Tell me today's date.", "What day is today?" | Read from your computer's clock. |
| Websites | "Open Google", "Open YouTube", "Open GitHub", "Open Gmail", "Open Stack Overflow" | Opens your default browser. Any other site is refused. Vosk often hears "GitHub" as "get hub", and that works too. |
| Notes | "Save a note", "Save a note that the viva is on Tuesday", "Show my saved notes", "Read my latest note", "Delete a note" | Notes are saved in `data/notes.json`. If you do not give the text, Sage asks for it. Deleting asks which note, then asks you to confirm. |
| Calculator | "What is 15 percent of 200?", "Calculate twelve times seven", "Subtract 4 from 10", "(5 + 3) * 2", "What percent is 30 of 120?" | Handles + - * /, brackets, decimals, percentages and spoken numbers. |
| Study help | "Give me a study tip", "Motivate me to study", "Give me a productivity tip", "Give me a programming tip", "Explain TF-IDF" | Predefined content. Tips do not repeat back to back. |
| Reminders | "Add a study reminder", "Remind me to revise chapter five", "Show my reminders", "Delete a reminder" | Saved in `data/reminders.json`. **Sage does not send alerts.** It only stores reminders and reads them back when you ask. |
| Other | "Help", "What can you do?", "Thank you", "Goodbye", "Cancel" | Help lists everything. Cancel stops a question Sage asked you. |
| Anything else | "Tell me a joke", "Shut down the computer" | A polite fallback. System commands are never run. |

Concepts Sage can explain: Machine learning, Artificial intelligence, Deep learning, Neural network, Supervised learning, Unsupervised learning, Overfitting, Train test split, Confusion matrix, Precision and recall, F1 score, Accuracy, TF-IDF, Logistic regression, Natural language processing, Speech recognition, Text to speech, Vosk, Intent classification, Confidence score, Algorithm, Recursion, Big O notation, Object oriented programming, Variable, Function, Loop, List, Dictionary, Data structure, Git, Python, Pomodoro technique, Active recall, Spaced repetition, Data science.

Some commands start a short conversation. After "Delete a note", Sage asks which one, then asks "Are you sure?". Only a clear yes deletes anything. A question that gets no answer for 60 seconds expires, and saying something unrelated simply starts a new command.

## Project structure

```
voice_ai_assistant/
|-- main.py                     start the app (python main.py --check prints diagnostics)
|-- requirements.txt
|-- README.md
|-- VIVA_PREPARATION.md         questions and answers for the viva, plus a code walkthrough
|-- assistant/                  everything that is not drawing the window
|   |-- config.py               folders, file names and constants
|   |-- speech_recognition.py   microphone and Vosk, with friendly errors
|   |-- speech_output.py        pyttsx3 on a background thread
|   |-- text_cleaner.py         text cleaning before the model sees a command
|   |-- number_words.py         "twenty five" -> 25
|   |-- intent_classifier.py    loads the saved model and predicts with a threshold
|   |-- command_handler.py      one function per intent, plus follow-up questions
|   |-- slots.py                finds the website, note text, note number, yes or no
|   |-- calculator.py           safe calculator (hand-written parser, no eval)
|   |-- notes_manager.py        notes stored in JSON
|   |-- reminder_manager.py     reminders stored in JSON
|   |-- json_store.py           shared load and save code, survives a corrupt file
|   |-- study_content.py        tips, motivation and the 36 concept explanations
|   `-- settings.py             voice speed, volume, threshold, saved between runs
|-- ml/
|   |-- dataset.py              reads the phrases, cleans them, removes duplicates
|   |-- train_model.py          trains, evaluates and saves the model
|   |-- evaluate_system.py      end-to-end task success and response time
|   |-- speech_evaluation.py    optional: word error rate on your own recordings
|   `-- saved_model/            intent_model.joblib, vectorizer.joblib, evaluation.json,
|                               confusion_matrix.csv, system_evaluation.json
|-- data/
|   |-- intents.json            the labelled training phrases (edit this to teach Sage)
|   |-- unseen_commands.json    separate phrases used only for testing
|   |-- speech_test_phrases.txt phrases to read aloud for the speech evaluation
|   |-- notes.json              your notes (created and updated by the app)
|   `-- reminders.json          your reminders
|-- ui/
|   |-- dashboard.py            the main window, threads and every button action
|   |-- pages.py                settings page and model evaluation page
|   |-- chat_view.py            chat bubbles drawn on a canvas
|   |-- widgets.py              rounded cards, pill buttons, microphone button, sliders
|   `-- theme.py                colours, fonts and ttk styles
|-- models/                     put the Vosk model folder here
|-- assets/screenshots/
`-- tests/
    |-- test_assistant.py
    `-- test_speech_evaluation.py
```

## The machine learning part

**Intents.** An intent is what the user wants to do. There are 21: greeting, ask_time, ask_date, open_website, save_note, show_notes, read_latest_note, delete_note, calculate, study_tip, motivation, productivity_tip, programming_ai_tip, explain_concept, add_reminder, show_reminders, delete_reminder, help, thanks, goodbye and unknown. The `unknown` intent holds everything Sage should not act on: weather, jokes, system commands, noise and similar.

**Dataset.** `data/intents.json` holds 2,266 example phrases. After cleaning, 94 turned out to be duplicates (for example "what is 5 plus 3" and "what is 7 plus 2" both become "what is num plus num"), and they were removed before the split so the same sentence cannot appear in both the training and test data. That leaves 2,172 unique examples and no phrase that is labelled with two different intents.

**Cleaning.** Lower case, symbols become words (`+` becomes "plus", `C++` becomes "c plus plus"), and every number, written as digits or as words, becomes the single token `num`. The model therefore learns the shape of "what is num plus num" instead of memorising particular numbers. The calculator reads the original text, not the cleaned text, so it still gets the real numbers.

**Features.** Two TF-IDF views of the text are combined: words and pairs of words, and short groups of letters. The letter groups help with spelling variants and words that were not in the training data. Together they give 8,538 features.

**Model.** Logistic regression with `C=100`. It gives a probability for each intent, and the highest one is the prediction. If the highest probability is below the confidence threshold (40% by default, adjustable on the Settings page) the answer becomes `unknown`.

**Choosing the settings.** The feature settings and `C` were chosen with 5-fold cross-validation on the training split only. The confidence threshold was chosen from out-of-fold predictions on the training data, which is the table on the "Confidence threshold" tab of the Model page.

**Training it again.** Run `python ml/train_model.py`, or click **Retrain model** on the Model page. Both write the model files, `evaluation.json` and `confusion_matrix.csv`. If the saved model was made with a different scikit-learn version than the one installed, the app retrains automatically at start-up, which takes a few seconds.

**Teaching Sage a new phrase.** Add it to the right list in `data/intents.json`, then retrain. To add a whole new command, add an intent to that file, write a `do_...` method in `assistant/command_handler.py`, add it to the `handlers` dictionary, and add a test.

## Evaluation results

These numbers come from running the scripts in this repository. They are saved in `ml/saved_model/evaluation.json` and `system_evaluation.json`, and the Model evaluation page shows them with the full classification report and confusion matrix.

### Intent classifier

| Measure | Result |
| --- | --- |
| Unique training examples after cleaning | 2,172 |
| Supported intents | 21 |
| Split (stratified, `random_state=42`) | 1,737 for training, 435 for testing |
| Training accuracy | 100.0% |
| **Testing accuracy** | **92.9%** |
| Precision, recall, F1 (weighted average, test split) | 0.930, 0.929, 0.928 |
| Precision, recall, F1 (macro average, test split) | 0.939, 0.940, 0.938 |
| 5-fold cross-validation on all data | 91.2% (plus or minus 1.4%) |
| 162 fresh phrasings written after the training data was frozen | 96.3% correct |

Twelve of the 21 intents score 0.95 F1 or higher. The weakest are the ones whose meaning overlaps: productivity tip (0.84), goodbye (0.84), unknown (0.85), greeting (0.86) and thanks (0.88). Unknown is the hardest because it is a catch-all. Six of the 162 fresh phrasings were wrong, and the Model page lists them.

**How much to trust these numbers.**

- Training accuracy is 100% and test accuracy is 92.9%. That gap is mild overfitting: the model has more features than examples and can memorise the training data. Test accuracy is the honest figure.
- The settings were tuned on the training split only, but the overall test score was visible during development, so treat 92.9% as slightly optimistic. The 162 fresh phrasings were written after the data was frozen and were not used to change anything.
- All phrases were written for this project. They are typed or spoken-style sentences. Real speech passes through Vosk first, and its mistakes (for example "get hub") reduce accuracy further. Test with your own voice.

### Confidence threshold

| Threshold | Cross-validation accuracy | Held-out accuracy | Held-out phrases rejected |
| --- | --- | --- | --- |
| 0.20 | 89.3% | 93.8% | 0.0% |
| 0.30 | 89.4% | 93.8% | 0.3% |
| **0.40 (default)** | **89.3%** | **93.5%** | **1.3%** |
| 0.50 | 88.7% | 92.6% | 4.4% |
| 0.60 | 87.6% | 92.0% | 7.7% |
| 0.80 | 83.1% | 88.6% | 16.6% |

Raising the threshold makes Sage refuse more often, including some answers that were right. Accuracy is flat up to about 0.40 and drops after that, so 0.40 is the highest threshold that costs nothing. It is the default.

### Whole system, text input

`python ml/evaluate_system.py` runs 48 realistic commands in 7 short sessions through the real classifier and the real command handler, and checks that the right task happened: the right URL was opened, the note was saved, the calculation was correct, the delete needed a confirmation, and unsafe requests were refused.

| Measure | Result |
| --- | --- |
| Commands tested | 48 |
| Intent accuracy | 100% |
| Task success rate | 100% |
| Reply time (classification and task, no speech) | mean 1.7 ms, median 1.4 ms, 95th percentile 3.4 ms |

This list was written by the project author and uses ordinary phrasing, so 100% here does not mean the classifier is perfect. The 92.9% and 96.3% figures above say how it does on new sentences.

### Speech recognition

Word error rate and transcription success depend on your microphone, accent and room, so they could not be measured here. Use the included tool on your own machine:

```
python ml/speech_evaluation.py record
python ml/speech_evaluation.py evaluate
```

`record` asks you to read 28 test phrases and saves them as clips. `evaluate` transcribes every clip with Vosk and reports the word error rate, how many clips were transcribed exactly, whether the intent was still correct after recognition, and the recognition time per clip.

## Testing

```
python -m unittest discover -s tests
```

116 tests cover greetings, date and time (with a fixed clock), website opening, notes (create, read, delete with confirmation, corrupt files, failed writes), calculator operations and invalid input, study tips and concepts, reminders, unknown commands, empty input, low-confidence predictions, follow-up questions, the safety filter, settings, the dataset, the saved model files, missing microphone, missing Vosk model, missing packages, speech output errors and the word error rate tool. Real notes and reminders are never touched, because every test uses temporary files.

**What was and was not tested.** This was built and tested in a Linux environment with no microphone, no sound card and no internet access to the Vosk download site. That means:

- Tested for real: the classifier and training, the command handler, the calculator, storage, the Tkinter interface (launched on a virtual display, driven through every page and state, screenshots checked by eye), the pyttsx3 start-up and worker thread with the Linux eSpeak engine, and the missing-microphone error produced by PortAudio.
- Tested with stand-ins: the listening loop, using a fake Vosk and a fake microphone that produce partial results, final text, silence and errors.
- **Not tested here:** real Vosk transcription, a real Windows microphone, Windows SAPI voices, and the Windows look of the interface (fonts differ from the screenshots, which use a Linux font). The code for these paths follows the official Vosk and sounddevice patterns, and every failure has a readable message, but please run `python main.py --check` and try the microphone on your own computer early, well before the deadline.

## Screenshots

These were captured on Linux with a simulated microphone, because the build environment had no audio hardware. The interface code is the same, but on Windows the font will be Segoe UI. Replace them with your own captures before submitting.

| | |
| --- | --- |
| ![Listening](assets/screenshots/02-listening.png) Listening, with the live transcript and level meter. | ![Settings](assets/screenshots/03-settings.png) Settings: voice, microphone, threshold. |
| ![Report](assets/screenshots/04-model-report.png) Classification report. | ![Confusion matrix](assets/screenshots/05-confusion-matrix.png) Confusion matrix. |
| ![Try it](assets/screenshots/06-try-the-classifier.png) Try the classifier: type a sentence and see the top three intents. | |

## Settings, data and privacy

- Settings (voice speed, volume, spoken replies on or off, confidence threshold) are saved in `data/settings.json` when you change them.
- Notes and reminders are plain JSON files in `data/`. You can open them in any editor. If a file is damaged, the app renames it to `.broken` and starts with an empty list instead of crashing.
- Nothing is sent anywhere. The only network use is your browser, when you ask Sage to open a website.
- Sage opens only the five approved websites. It never runs terminal or operating system commands, and the calculator never uses `eval`: it has its own small parser that accepts numbers, brackets and `+ - * /` only.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| "The Vosk speech model was not found" | Follow step 2 of the quick start. The folder `am` must be inside a folder under `models`. Click **Check again** on the Settings page after copying it. |
| "I could not use the microphone" | In Windows open Settings, Privacy and security, Microphone. Turn on "Let desktop apps access your microphone". Check that the right input device is the default, and close other programs that use the microphone, such as Teams or Zoom. |
| "The microphone is not sending any sound" | The microphone is muted or blocked. Check the mute switch and the privacy setting above, then use **Test microphone** on the Settings page. |
| Sage hears you but the words are wrong | The small Vosk model is fast but not perfect. Speak clearly, reduce background noise, and keep the microphone close. For better accuracy, download a larger English model from the same Vosk page and put its folder in `models`. If several models are there, the first folder in alphabetical order is used. |
| No spoken replies | Open Settings. The voice engine line explains why. Check that Windows has a voice installed (Settings, Time and language, Speech) and that "Speak replies" is on. |
| `pip install` fails | Update pip with `python -m pip install --upgrade pip`, make sure Python is 64-bit and version 3.9 or newer, and try again. |
| PowerShell refuses to activate the virtual environment | Use Command Prompt instead, or run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that PowerShell window. |
| "Tkinter is missing" | Reinstall Python from python.org and keep "tcl/tk and IDLE" ticked. |
| "The intent classifier could not be loaded or trained" at start-up | The saved model does not match your scikit-learn version and the app could not write a new one. Make sure `ml/saved_model` is writable, then run `python ml/train_model.py` to see the real error message. |
| Sage keeps saying "I am not sure" | Lower the confidence threshold on the Settings page, or try the sentence on the Model page's "Try the classifier" tab to see what the model thinks. |

## Limitations

- Sage understands the 21 intents it was trained on. A request that is phrased very differently from the training phrases may be misunderstood or refused. A request for something unsupported, but worded like a supported one, can be routed to the wrong intent. The worst case is a wrong question, never a system change: unsafe requests are blocked and nothing outside the five websites, the notes file and the reminders file is touched.
- Speech recognition depends on accent, microphone and noise. The small Vosk model gets about the vocabulary of everyday speech and misses rare words and names.
- Reminders are stored and read back on request. There are no alarms or background notifications.
- English only. There is no wake word, so you tap the microphone each time, and Sage cannot listen while it is speaking.
- Explanations and tips are predefined. Sage cannot answer open-ended questions, and it deliberately does not use a large language model.
- Text to speech quality depends on the voices installed in Windows.
- The interface is a single window made for Windows desktops. On very high-DPI screens Windows will scale it, which can make the text slightly soft.

## Future improvements

- A wake word, so no tapping is needed, and continuous listening with a push-to-talk key.
- Reminders with a time and real notifications.
- More training phrases, ideally recorded from many different speakers and passed through Vosk, so the classifier learns the mistakes Vosk makes.
- Retrain on the full dataset once the settings are final, instead of keeping 20% for testing.
- Stop-speaking button (needs a text to speech engine that can be interrupted safely).
- Urdu or mixed-language commands with a multilingual Vosk model.
- Calendar and timetable support, and a spaced repetition quiz built from the notes.

## References

- Vosk Speech Recognition Toolkit: https://alphacephei.com/vosk/
- scikit-learn, TfidfVectorizer: https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html
- scikit-learn, LogisticRegression: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html
- pyttsx3: https://pyttsx3.readthedocs.io/en/latest/
- sounddevice: https://python-sounddevice.readthedocs.io/
- Python Tkinter documentation: https://docs.python.org/3/library/tkinter.html
