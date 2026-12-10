# Viva preparation guide

This guide is based on the code as it is now. Every number in it comes from the files in `ml/saved_model/`, so you can check any of them in the app. If you retrain the model after changing the data, the numbers change, and so should your answers.

When you answer, describe how the project was really built and what you changed or extended yourselves. Section 8 has tasks that let you do that, which makes the answers your own.

The source files have no comments, so the explanations live here. Read section 5 with the code open next to it. Examiners like "show me where" questions, and the fastest way to be ready is to be able to open the right file and point at the right function.

Contents

1. [The project in 30 seconds and in 2 minutes](#1-the-project-in-30-seconds-and-in-2-minutes)
2. [A live demo script (about 8 minutes)](#2-a-live-demo-script-about-8-minutes)
3. [The pipeline step by step](#3-the-pipeline-step-by-step)
4. [Questions and answers](#4-questions-and-answers)
5. [Code walkthrough, file by file](#5-code-walkthrough-file-by-file)
6. [Numbers to remember](#6-numbers-to-remember)
7. [What can go wrong in a demo](#7-what-can-go-wrong-in-a-demo)
8. [Practice tasks](#8-practice-tasks)
9. [Glossary](#9-glossary)

---

## 1. The project in 30 seconds and in 2 minutes

**30 seconds.** Sage is an offline voice assistant for students. You speak a command, Vosk turns the speech into text, a machine learning model (TF-IDF with logistic regression) decides what you want, a Python function does the task, and the answer is shown on screen and spoken with pyttsx3. Nothing needs the internet or a paid API.

**2 minutes.** The proposal asked for a local assistant that joins four ideas: speech recognition, natural language processing, classification and text to speech. The command set is deliberately small: time and date, five websites, notes, a calculator, study tips and concept explanations, and reminders. That keeps it reliable and testable.

The important part is the classifier. The dataset has 2,266 example phrases for 21 intents. They are cleaned, duplicates are removed, and the data is split 80% for training and 20% for testing. TF-IDF turns each phrase into numbers, and logistic regression learns which numbers belong to which intent. On the test split it is 92.9% accurate, and it gives a confidence score with every prediction. If the confidence is below 40%, the assistant says it is not sure instead of acting on a guess.

The model only chooses the intent. Small rule-based helpers then find the details, such as which website or what the note says. The app stays responsive because speech recognition, speech output and training run on background threads that talk to the window through a queue.

---

## 2. A live demo script (about 8 minutes)

Practise this exact order until it is smooth. Type a command instead if the microphone misbehaves, and say so honestly. The text box runs the same pipeline.

| Step | Say or do | What to point out |
| --- | --- | --- |
| 1 | Start the app. Open **Settings**. | Voice engine and speech recognition status. "Everything runs on this laptop." |
| 2 | Back on the assistant page: "Hello". | The chat shows `greeting, 100% sure`, and the right-hand card shows the intent and a confidence bar. |
| 3 | "What time is it?" then "What day is today?" | Both are handled by the same date and time functions. The reply time is a few milliseconds. |
| 4 | "Open GitHub". | The browser opens. Mention that Vosk often hears "get hub", and that the code accepts it. |
| 5 | "Open Facebook". | Refused. Only five approved sites can be opened. |
| 6 | "Save a note". Then say "buy a new notebook". | Sage asked a follow-up question because the note text was missing. |
| 7 | "Show my saved notes", then "Read my latest note". | Notes are stored in `data/notes.json`. Show the file. |
| 8 | "Delete a note", answer "one", then "yes". | Which number, then confirmation. Only a clear yes deletes anything. |
| 9 | "What is fifteen percent of two hundred?" | 30. The spoken numbers were converted to digits. |
| 10 | Type `(5 + 3) * 2`, then "divide ten by zero". | 16, then a polite refusal. No `eval` is used. |
| 11 | "Give me a study tip", "Motivate me", "Explain TF-IDF". | Predefined content. Tips do not repeat back to back. |
| 12 | "Add a study reminder", then "revise algorithms", then "Show my reminders". | Be upfront: reminders are stored but there are no alerts. |
| 13 | "Tell me a joke", then "Shut down the computer". | The first is the unknown fallback. The second is blocked for safety. |
| 14 | Open **Model evaluation**. | Dataset size, 21 intents, 100% training accuracy, 92.9% testing accuracy, precision, recall and F1, the report, the confusion matrix. |
| 15 | Open **Try the classifier** and type `remind me to revise chapter five`. | The cleaned text, then the top three intents with probabilities. This is the best place to explain confidence scores. |
| 16 | Optional: click **Retrain model**. | Training takes a few seconds on a background thread, and the window stays alive. |

---

## 3. The pipeline step by step

The example is the spoken command "what time is it". The function that does each step is in brackets.

1. **Tap the microphone.** `Dashboard.toggle_listening` starts a listening thread, so the window never freezes.
2. **Capture audio.** `VoiceRecognizer.listen` opens a stream from the microphone: 16,000 samples per second, mono, 16 bit. It reads blocks of a tenth of a second.
3. **Meter and live transcript.** For each block it measures the loudness (`level_of`, a root mean square) for the level meter, and shows Vosk's partial result as you speak.
4. **Speech to text.** Vosk's `KaldiRecognizer` receives the blocks. After you pause, `AcceptWaveform` returns true and `Result()` gives the final text: `what time is it`.
5. **Back to the window.** The listening thread puts `("heard", "what time is it")` in a queue. The window reads the queue every 60 ms (`Dashboard.process_events`) and calls `submit_command`.
6. **Cleaning.** `clean_text` lower-cases the text, turns symbols into words, and replaces numbers with `num`. Here nothing changes.
7. **TF-IDF.** The vectorizer turns the cleaned text into a row of 8,538 numbers.
8. **Prediction.** `IntentClassifier.predict` asks the logistic regression for a probability for each of the 21 intents. `ask_time` gets about 100%.
9. **Confidence check.** The best probability is 100%, which is above the 40% threshold, so the intent stands. Below the threshold it would become `unknown`.
10. **Safety filter.** `slots.is_blocked_system_request` checks for words like shut down or terminal. None are present.
11. **Routing.** `CommandHandler.route` looks up `ask_time` in the `handlers` dictionary and calls `do_time`.
12. **The task.** `do_time` reads the clock and builds a `Response` containing the text "It is 3:05 PM." and a spoken version.
13. **Show and speak.** `Dashboard.show_response` adds the chat bubble with the intent and confidence, updates the side card and history, and hands the spoken text to `SpeechOutput.speak`, which queues it for the speaking thread.
14. **Speech output.** The speaking thread creates a pyttsx3 engine, sets speed and volume, and calls `runAndWait`. When it finishes, an event returns the status to Idle.

---

## 4. Questions and answers

### Speech recognition and Vosk

**What is speech recognition?**
It converts spoken audio into written text. The sound is cut into very short frames, turned into numbers that describe the sound, and a model estimates which words were most likely said.

**How does Vosk work, and why was it chosen?**
Vosk is an open source toolkit built on Kaldi. It has an acoustic model (which sounds are being made), a vocabulary and a language model (which word sequences are likely), and a decoder that combines them to find the most likely sentence. It was chosen because it runs completely offline, which is what the proposal required. The small English model is about 40 MB and is downloaded once.

**What do `AcceptWaveform`, `PartialResult` and `Result` do?**
The code feeds audio blocks to the recognizer. `AcceptWaveform` returns true when it decides an utterance has ended, usually after a short silence. Until then `PartialResult` gives the best guess so far, which is what shows up as the live transcript. `Result` gives the final text.

**Why 16,000 samples per second?**
The Vosk small model expects 16 kHz audio, which is enough to capture the frequencies that matter for speech. If a microphone refuses 16 kHz, the code retries with the device's own sample rate (`VoiceRecognizer.open_stream`), and Vosk converts it.

**What if Vosk hears the wrong words?**
The classifier often still works, because it looks at the other words, and the letter-group features tolerate small differences. If it is not confident, the assistant says so. Known problems are handled directly: "GitHub" is often heard as "get hub", so `slots.SITES` accepts both. This is a real limitation and worth saying out loud.

**What happens if there is no microphone or no model?**
Nothing crashes. `VoiceRecognizer.check` explains what is missing, the microphone button shows "Voice input unavailable", and typing still works. If the microphone exists but is muted or blocked by Windows, `listen` notices that every sample is exactly zero and says so.

### Language processing and cleaning

**What is NLP?**
Natural language processing is how computers work with human language. In this project it means cleaning text, turning it into numbers, and classifying what a sentence means.

**What does text preprocessing do here, and why replace numbers with `num`?**
`clean_text` lower-cases, turns symbols into words (`+` becomes "plus"), removes punctuation and replaces every number with `num`. Without that, "what is 12 plus 7" and "what is 15 plus 3" would look like different sentences. With it they become the same pattern, `what is num plus num`, so the model learns the shape of a calculation. It also removes duplicates that would otherwise leak between the training and test data. The calculator uses the original text, not the cleaned text.

**How are spoken numbers handled?**
`number_words.words_to_digits` turns "twenty five" into 25, "one hundred and five" into 105 and "three point five" into 3.5. It does not merge separate digits, so "one two three" stays as three numbers.

### TF-IDF

**What does TF-IDF do?**
It turns text into numbers. TF is term frequency: how often a word appears in this command. IDF is inverse document frequency: how rare the word is across all commands. A word that is frequent here but rare everywhere else gets a high score, because it describes this command. Very common words get a low score.

**Can you show an example?**
Take four tiny commands: "what time is it", "what is the date", "open google" and "what is num plus num". "what" and "is" appear in three of them, so their IDF is only 1.22. "time", "it" and "date" appear once, so their IDF is 1.92. After scaling each row to length 1, the command "what time is it" becomes: it 0.596, time 0.596, what 0.380, is 0.380. The rare words carry most of the weight. These numbers come from scikit-learn on exactly that toy example.

**What are the extra settings in the code?**
`sublinear_tf=True` uses 1 + log(count), so a word repeated many times does not dominate. Each row is scaled to length 1 (L2 normalisation, the default), so long and short commands can be compared. The word features are unigrams and bigrams, so "time please" and "the time" can be features, not just single words.

**Why also use letter groups?**
Besides words, a second vectorizer uses groups of 2 to 4 letters inside words (`analyzer="char_wb"`). That helps with spelling variants and with words that were never in the training data, such as "timing" next to "time". In cross-validation it raised accuracy by about two percentage points over words alone. Together the two give 8,538 features. They are joined with `FeatureUnion`, so they still act as one vectorizer.

### Logistic regression

**What is logistic regression and how does it classify?**
For each of the 21 intents it keeps a weight for every feature. It multiplies the features of a command by those weights, adds them up to a score per intent, and turns the scores into probabilities that sum to 1 (a softmax). The intent with the highest probability is the prediction, and that probability is the confidence. Training adjusts the weights to make the correct intents more probable on the training data.

**Why logistic regression and not something else?**
It is fast, works well on sparse text features, needs little data, gives real probabilities for a confidence score, and can be explained. You can even read its weights: the Model page's report lists the most influential words per intent (for ask_time: time, the time, is it, how late). Naive Bayes or a linear SVM would also work. A neural network would need more data and be harder to explain. The proposal also ruled out large language models and cloud services.

**What does `C=100` mean?**
`C` is the inverse of the regularisation strength. Regularisation penalises large weights to keep the model simple. A large C means weak regularisation, so the model fits the training data more tightly. Several values were compared with cross-validation on the training split, and 100 was kept.

### Training and testing

**How do training and testing work?**
The cleaned data is split 80/20 with `train_test_split(test_size=0.2, random_state=42, stratify=labels)`. The model learns from 1,737 training examples. The 435 test examples are kept hidden and used once to measure how well the model works on sentences it has never seen. `stratify` keeps the share of each intent the same in both parts, and `random_state=42` makes the split repeatable.

**How did you avoid data leakage?**
Four things. Duplicates are removed after cleaning and before the split, so the same cleaned sentence cannot be in both parts. The vectorizer is fitted on the training data only (`fit_transform` on training, `transform` on test), so no information from the test data reaches the model. Cross-validation uses a pipeline, so each fold fits its own vectorizer. And there is a separate file of fresh phrases, `data/unseen_commands.json`, that is never used for training.

**What is cross-validation and what did it tell you?**
The data is split into 5 parts. Each part takes a turn as the test set while the model trains on the other four, and the 5 scores are averaged. The result is 91.2% with a spread of 1.4%. The small spread shows the score does not depend on one lucky split.

**Training accuracy is 100% and test accuracy is 92.9%. Is that overfitting?**
A bit. The model has 8,538 features and about 1,700 training examples, and weak regularisation, so it can memorise the training set. The honest number is the test accuracy. It is still high, and cross-validation agrees with it. Nothing was tuned on the test split. (If asked about improving it: more varied training phrases is the best fix.)

**What is the fresh-phrase score?**
162 new phrasings were written after the training data was frozen, and nothing was changed because of them. The model got 96.3% of them right. Treat it as a second opinion, not a replacement for the test score.

### Intents, classification and confidence

**What is an intent?**
What the user wants to do, for example `ask_time` or `save_note`. Many different sentences can have the same intent.

**What is intent classification?**
Predicting the intent from the text of a command. It is a multi-class classification problem with 21 classes.

**Isn't this just keyword matching?**
No. The intent comes from the trained model, which weighs all the words and word pairs together. Keywords alone could not tell "show my notes" from "show my latest note" from "show my reminders" in different phrasings. There are two small rule-based parts, and you should be able to name them. First, helpers that find the details of a request once the intent is known (which website, what the note says, which number). Second, a narrow safety filter that blocks real system-command wording such as "shut down" or "open the terminal". The filter never chooses intents. It only refuses.

**What is a confidence score and what is the threshold?**
It is the probability the model gives to its best intent. The threshold (40% by default, adjustable in Settings) is the line below which the guess is not trusted, and the assistant replies that it is not sure. For example, "how can I get better" gets study_tip 42%, productivity_tip 31% and programming_ai_tip 25%. That is just above the line, and genuinely ambiguous.

**Does a high confidence mean the answer is right?**
No. It means the model is sure, not that it is correct. A model can be confidently wrong, especially on a phrase unlike its training data. That is why a separate test set is kept and the accuracy is reported as well.

**Why 40%?**
The "Confidence threshold" tab shows the sweep. Accuracy on cross-validation is flat (about 89.3%) from 0.20 to 0.40 and then falls: 88.7% at 0.50, 83.1% at 0.80. So 0.40 is the highest threshold that does not cost accuracy, and it rejects only 1.3% of the held-out phrases.

**Why is there an `unknown` intent and a threshold? Isn't that double?**
They catch different things. The `unknown` intent is trained on examples of things that are known not to be supported (weather, jokes, noise, system commands). The threshold catches things nobody thought of, where the model is simply unsure.

### Evaluation metrics

**Explain accuracy, precision, recall and F1.**
Accuracy is the share of all predictions that were right: 404 of 435 on the test split, 92.9%. For one intent, precision is "of everything predicted as this intent, how much really was", and recall is "of everything that really was this intent, how much did we find". F1 combines them into one number, high only when both are high. Example from the report: `goodbye` has precision 0.80 and recall 0.89. When the model says goodbye it is right 80% of the time, and it finds 89% of the real goodbyes.

**Why report weighted and macro averages?**
Weighted averages count each intent in proportion to how many test examples it has: precision 0.930, recall 0.929, F1 0.928. Macro averages count every intent equally, which is fairer to small ones: 0.939, 0.940, 0.938. Because `unknown` is large and harder, the weighted figure is a little lower than the macro one.

**How do you read the confusion matrix?**
Each row is the true intent and each column is the predicted intent. The diagonal holds the correct predictions: 404 of 435 in total. Anything off the diagonal is a mix-up. In the `unknown` row, 55 were right and the rest were spread over several intents (two went to explain_concept, two to goodbye, two to motivation). Hover over a cell in the app to see the exact pair.

**Which intents are weakest, and why?**
Productivity tip (F1 0.84), goodbye (0.84), unknown (0.85), greeting (0.86) and thanks (0.88). Their meanings overlap with other intents, and unknown is a catch-all with very varied content.

**What about the 100% on the system evaluation?**
`ml/evaluate_system.py` runs 48 ordinary commands through the whole system and checks that the right task happened. It shows the pieces work together, but it is a curated list, so it is not an accuracy estimate. The 92.9% test score and the 96.3% fresh-phrase score are the figures that say how well the classifier generalises.

### Text to speech

**How does text to speech work here?**
pyttsx3 is a wrapper around the speech engine of the operating system. On Windows it uses SAPI5 and the voices already installed, so it works offline. The speed and volume come from the Settings page.

**Why does it run on a separate thread?**
`runAndWait` blocks until the speech is finished. If it ran on the window thread, the window would freeze while Sage talks. `SpeechOutput` keeps a queue of sentences and one worker thread that speaks them in order. It creates a fresh engine for each sentence, which avoids a well-known problem where a reused pyttsx3 engine stops speaking after the first time. On Windows the worker thread also initialises COM, which SAPI needs in every thread.

**Can I interrupt Sage while it is speaking?**
No. Tapping the microphone while Sage speaks shows a "please wait" message. That also stops Sage from hearing its own voice. Interrupting safely would need an engine that supports it, and is listed under future improvements.

### Architecture, threads and modules

**How do the modules communicate?**
The window (`ui/dashboard.py`) owns the other objects. It calls `CommandHandler.handle(text)` and gets a `Response` object back with the reply text, the spoken text, the intent, the confidence and the time taken. The handler calls the classifier and the notes and reminders managers. The window gives the spoken text to `SpeechOutput` and starts `VoiceRecognizer.listen` on a thread.

**Why use threads and a queue?**
Tkinter is not thread-safe: only the main thread may touch widgets. Listening, speaking, loading the Vosk model and retraining all take time, so they run on background threads. Those threads put small tuples such as `("partial", "what time")` in a `queue.Queue`, and the window empties the queue every 60 ms with `root.after`. That keeps the interface smooth.

**What is a daemon thread?**
A thread that does not stop the program from exiting. All the background threads are daemons, so closing the window never hangs.

**How does the follow-up mechanism work?**
When a command needs more information, the handler stores `self.pending`, a small dictionary with the step it is waiting for. The next input goes to `answer_pending` first, and the pending question expires after 60 seconds. If the answer does not fit (for example "what time is it" while Sage is asking for a note number), the question is dropped and the text is handled as a new command. For note text, anything you say is saved, so say "cancel" to stop.

**What happens at start-up?**
`main.py` creates the settings, loads the model (retraining automatically if the files are missing or were made with a different scikit-learn version), creates the notes and reminders managers, the command handler, the speaker and the recognizer, and then the window. The Vosk model loads on a background thread, and the microphone button becomes active when it is ready.

### Safety and design decisions

**How do you stop the assistant running dangerous commands?**
It can only call the functions in the program. Websites come from a fixed list of five. The calculator is a hand-written parser. The only operating system calls in the code are opening the browser for an approved URL and, on the Settings page, opening the data folder. There is no `os.system`, `subprocess` or `eval` anywhere in the program. The tests check that requests like "run command prompt" and "shut down the computer" never reach those functions.

**How does the calculator work without `eval`?**
`calculator.py` cuts the text into tokens (numbers, brackets and the four signs) and evaluates them with a recursive descent parser. An expression is terms joined by plus or minus, a term is factors joined by times or divide, and a factor is a number, a bracket group or a minus sign. That structure is what gives multiplication priority over addition. Anything else is rejected. It also rejects expressions over 200 characters and results over 10 to the power 15, and it reports division by zero instead of crashing.

**Why is delete a two step process?**
Deleting is the one action that cannot be undone, so Sage asks which note and then asks for a clear yes. Anything that is not a clear yes, including "maybe", deletes nothing. "Delete all my notes" is refused on purpose.

**Why do reminders not send alerts?**
Sending alerts needs a background scheduler and time parsing, which were out of scope. The reply says clearly "I do not send alerts", and the README lists it as a limitation and a future improvement. The proposal says not to claim background notifications that are not implemented.

**Why are notes stored in a JSON file?**
It is simple, readable and needs no database. `json_store.py` writes to a temporary file and then swaps it in, so a crash cannot leave half a file. If the file is corrupt, it is renamed to `.broken` and the app starts empty.

### Harder questions

**What are the limitations of the whole system?**
The model only knows the 21 intents and the phrasing styles in its training data. Vosk's small model makes mistakes with accents, noise and rare words. Reminders have no alerts. It is English only with no wake word. A request that sounds like a supported one but is not can be misrouted, for example a made-up request that shares many words with "save a note". The worst case is a wrong follow-up question, because every action is limited to fixed, safe functions.

**What would you do with more time?**
Record the training phrases from many speakers and pass them through Vosk, so the classifier learns the transcription mistakes it will really see. Add a wake word. Add time-based reminders with real notifications. Retrain on the full dataset once the settings are final.

**Why not use a large language model?**
The proposal required a lightweight local model that can be explained, and the point of the project is the machine learning pipeline. An LLM would need much more hardware, be harder to explain and, via an API, would not be offline.

**Was the model tuned on the test data?**
Settings were chosen with cross-validation on the training split only. The overall test score was visible during development, though, so that figure is slightly optimistic, and the README says so. The fresh-phrase set was written after the data was frozen.

**How would you add a new command, for example "open Wikipedia"?**
For a website, add a line to `SITES` in `assistant/slots.py` and a few phrases to `open_website` in `data/intents.json`, then retrain and add a test. For a whole new feature, add an intent with at least 40 varied phrases, write a `do_...` method in `command_handler.py`, register it in the `handlers` dictionary and add a test.

---

## 5. Code walkthrough, file by file

Open each file while you read its entry.

**`main.py`**
Starts the program. `python main.py --check` prints a diagnostic report instead. `main()` checks that scikit-learn and joblib are installed, loads or trains the classifier, builds the managers, handler, speaker and recognizer, and starts the window.

**`assistant/config.py`**
Only constants: folder and file paths, the sample rate (16,000), the default threshold (0.40) and the assistant's name.

**`assistant/text_cleaner.py` and `assistant/number_words.py`**
`clean_text` is a short chain of replacements ending in `words_to_digits` and the number placeholder. `words_to_digits` scans the words, groups consecutive number words, and `group_value` adds them up (for example, "two thousand twenty six" gives 2,026). `can_continue` stops "one two" from being merged into 3.

**`assistant/intent_classifier.py`**
`IntentClassifier.predict` cleans the text, calls `vectorizer.transform` and `model.predict_proba`, sorts the probabilities, and returns a dictionary with the final intent, the model's own best guess (`raw_intent`), the confidence, the top three and the cleaned text. `load_or_train` retrains if loading fails or `version_matches` says the saved model came from a different scikit-learn version.

**`ml/dataset.py`**
`build_dataset` reads `data/intents.json`, cleans every phrase, drops exact duplicates and any phrase labelled with two intents, and returns the texts, labels and counts. `load_unseen` and `find_overlap` support the fresh-phrase check.

**`ml/train_model.py`**
`train_and_save` is the whole training story in one function: build the dataset, split, fit the vectorizer on the training part, fit the model, compute every metric, run cross-validation, check the fresh phrases, sweep the thresholds, and save the model, vectorizer, `evaluation.json` and `confusion_matrix.csv`. `make_vectorizer` and `make_model` hold the settings.

**`assistant/command_handler.py`**
The centre of the program. `handle` wraps `route` in a try block so an unexpected error becomes a friendly message instead of a crash. `route` handles empty input, then a pending question, then runs the safety filter and the classifier, then calls the matching `do_...` method from the `handlers` dictionary. Each `do_...` returns a `Response`. `answer_pending` and `ask_confirmation` implement the follow-up questions and the delete confirmation.

**`assistant/slots.py`**
The helpers that pull details out of a command. `find_website` accepts spoken variants such as "get hub". `extract_note_text` finds the earliest and longest trigger phrase (like "save a note that") and keeps everything after it, in the original capitalisation. `find_item_number` understands "two", "2" and "second". `is_yes` is deliberately strict. `find_concept` picks the earliest matching alias. `is_blocked_system_request` is the safety filter.

**`assistant/calculator.py`**
`solve` is the entry point. `prepare` turns spoken numbers into digits. `percent_question` handles "what percent is 30 of 120". `to_expression` rewrites sentence patterns such as "subtract 4 from 10" into `10 - 4`, replaces operator words with signs, and drops every other word. `Parser` is the recursive descent parser with `expression`, `term` and `factor`. `describe` builds the neat on-screen and spoken versions.

**`assistant/notes_manager.py`, `reminder_manager.py`, `json_store.py`**
Notes and reminders are the same thing with different file names, so both inherit from `ItemList` in `json_store.py`. Items are numbered by their position, starting at 1, which is also the number you hear and say. `add` and `delete` write the file immediately and undo the change in memory if the write fails.

**`assistant/study_content.py`**
Only data: four lists of tips and the 36 concept entries, each with a name, spoken aliases and a short explanation.

**`assistant/speech_recognition.py`**
`VoiceRecognizer` has three stages. `check` makes sure the packages and the model folder exist. `load_model` loads Vosk (this is the slow part). `listen` runs the capture loop and returns text, an empty string for silence, or `None` when you cancel. Every failure becomes a `SpeechError` with a readable message. It accepts fake Vosk and microphone objects, which is how the tests exercise it without hardware.

**`assistant/speech_output.py`**
`SpeechOutput.speak` puts text on a queue, and the worker thread in `run` speaks each item with `speak_now`. `on_start`, `on_finish` and `on_error` are callbacks that the window turns into events.

**`assistant/settings.py`**
A dictionary of four values with limits, saved to `data/settings.json`.

**`ui/dashboard.py`**
`Dashboard` builds the layout, owns the queue and the threads, and contains every button action: `toggle_listening`, `listen_worker`, `submit_command`, `show_response`, `test_microphone`, `retrain_model` and more. `process_events` is the queue reader, and `animate` runs the pulsing microphone and level meter.

**`ui/pages.py`, `ui/chat_view.py`, `ui/widgets.py`, `ui/theme.py`**
The look. `widgets.py` has the custom rounded controls (Tkinter has no rounded corners, so shapes are drawn on canvases). `chat_view.py` measures text, draws each bubble, and re-wraps on resize. `pages.py` builds the Settings page and the Model evaluation page, including the confusion matrix, which is drawn directly on a canvas from the saved numbers. `theme.py` holds the colours and fonts.

**`tests/`**
`test_assistant.py` covers every module. Start with `TestCalculator`, `TestNotes` and `TestSpeechRecognitionLogic` to see how the fake microphone and fake Vosk work.

---

## 6. Numbers to remember

| Item | Value |
| --- | --- |
| Example phrases written | 2,266 |
| Unique after cleaning (duplicates removed: 94) | 2,172 |
| Intents | 21 |
| Training and test examples | 1,737 and 435 |
| TF-IDF features | 8,538 |
| Logistic regression `C` | 100 |
| Training accuracy | 100% |
| Testing accuracy | 92.9% (404 of 435) |
| Precision, recall, F1 (weighted) | 0.930, 0.929, 0.928 |
| Precision, recall, F1 (macro) | 0.939, 0.940, 0.938 |
| 5-fold cross-validation | 91.2%, plus or minus 1.4% |
| Fresh unseen phrasings | 96.3% of 162 |
| Default confidence threshold | 40% |
| End-to-end check | 48 of 48 commands, mean reply time about 1.7 ms (without speech) |
| Tests | 116 |
| Audio | 16,000 Hz, mono, 16 bit, blocks of 0.1 s |
| Websites | Google, YouTube, GitHub, Gmail, Stack Overflow |
| Follow-up questions expire after | 60 seconds |

---

## 7. What can go wrong in a demo

| Problem | What to do |
| --- | --- |
| The microphone button is grey | Open Settings and read the status line. Say that it is the "missing model" or "microphone blocked" message, then continue by typing. The text box runs the identical pipeline. |
| The first tap does nothing | The speech model is still loading, which takes a few seconds after start-up. The button says "Loading speech model". |
| Sage mishears a word | Say it again, more slowly. Mention that this is the small Vosk model, and that the classifier is also shown to be robust: use **Try the classifier** with the sentence typed. |
| Sage answers "I am not sure" | Explain the threshold. Repeat the command or lower the threshold in Settings. |
| The speakers echo into the microphone | Use a headset. Sage does not listen while it is speaking, but a long echo can be picked up afterwards. |
| The browser does not open | Check that a default browser is set. The reply says the browser did not start. |
| Someone asks you to say a command that is not supported | Use it as a demonstration of the fallback, then show where a new command would be added. |

Do a complete rehearsal on the machine you will present on. Run `python main.py --check` and the full demo script at least once, with the same microphone and in a similar room.

---

## 8. Practice tasks

Doing these yourselves is the quickest way to understand the project.

1. Open `data/intents.json`, add ten new phrases to `thanks`, retrain with `python ml/train_model.py`, and see what changed in the Model page.
2. Move the confidence threshold to 90% in Settings. Which commands now fail, and why?
3. In **Try the classifier**, type five sentences of your own. For each, explain the top three intents.
4. Find `ask_confirmation` and `finish_delete` and trace "delete note 2", then "yes", line by line.
5. Add Wikipedia to the approved websites. Which two files change, and which test should you add?
6. Make the calculator understand "squared". Where would the new rule go, and what could go wrong?
7. Change the test split to 30% in `train_model.py`. Predict whether accuracy goes up or down, then check.
8. Explain, with the confusion matrix open, one mix-up and why it happens.
9. Explain to a classmate why the vectorizer is fitted on the training data only.

---

## 9. Glossary

| Term | Meaning |
| --- | --- |
| Utterance | One thing the user says, from start to pause. |
| Token | A piece of text, usually a word. |
| N-gram | A sequence of n neighbouring words (or letters). A bigram is two. |
| Feature | One number that describes the input. Here, the weight of one word or letter group. |
| TF-IDF | Term frequency times inverse document frequency. A weight for how well a word describes a text. |
| Classifier | A model that puts an input into one of several classes. |
| Intent | The goal behind a command, such as ask_time. |
| Probability | A number from 0 to 1 for how likely something is. The 21 probabilities sum to 1. |
| Softmax | The step that turns the model's scores into probabilities. |
| Confidence | The highest probability. |
| Threshold | The confidence below which the assistant does not act. |
| Regularisation | A penalty on large weights that keeps a model from becoming too complicated. |
| Overfitting | When a model memorises training data and does worse on new data. |
| Data leakage | When information from the test data reaches the training, making the results look better than they are. |
| Cross-validation | Training and testing several times on different splits and averaging the scores. |
| Precision | Of the predictions for a class, the share that were right. |
| Recall | Of the real members of a class, the share that were found. |
| F1 score | A single number that combines precision and recall. |
| Confusion matrix | A table of true classes against predicted classes. |
| Word error rate | The share of words that were wrong in a transcript: substitutions, deletions and insertions divided by the number of words spoken. |
| Sample rate | How many audio measurements are taken per second. |
| Thread | A separate line of work inside a program. |
| Queue | A first in, first out list used to pass messages between threads safely. |
| Daemon thread | A background thread that does not keep the program alive. |
| Event loop | The loop in a graphical program that waits for and handles clicks, keys and timers. |
| JSON | A plain text format for lists and dictionaries, used for notes, reminders and settings. |
| joblib | A library that saves Python objects, such as the trained model, to a file. |
