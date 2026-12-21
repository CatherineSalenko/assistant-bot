# Ada — personal voice assistant

Ada is a personal voice assistant that goes with you: at home, on a portable
device, and offline in the woods.

She listens, understands commands with her own small machine learning model,
and answers out loud. Speech recognition and speech synthesis run locally,
so the core works without the internet. Ada speaks Russian.

> Work in progress: Ada grows step by step.

## What Ada can do now

- **Wakes up by name** — say "Ада" and she is ready to listen
- **Greets you** depending on the time of day
- **Tells the time**
- **Weather forecast** for any city and day, from a natural phrase:
  "погода в среду в Минске" (weather on Wednesday in Minsk), up to 7 days ahead
- **Works offline** for cities she already knows: forecasts and city coordinates
  are cached on disk
- **Clear error messages** — tells you whether there is no network,
  the weather service failed, or the city was not found
- **Says when she did not understand** instead of guessing

## How it works

```
microphone → speech to text → command recognition → handler → text to speech
   Vosk          (offline)      scikit-learn model     weather,     Silero
                                                       time, …     (offline)
```

- **Command recognition** — not keyword matching: a TF-IDF + logistic regression
  classifier trained on example phrases from `data/intents.json`. If confidence
  is below 50%, Ada asks again.
- **Weather** — [Open-Meteo](https://open-meteo.com/) API (geocoding and forecast,
  no API key needed), with a local JSON cache.
- **Phrases** — answers are picked at random from `data/responses.json`, with
  correct Russian plural forms and city name cases.

## Tech stack

Python 3.12 · Vosk · Silero TTS · scikit-learn · httpx · pymorphy3 · pytest · uv

## Run it

Requirements: Python 3.12+, [uv](https://docs.astral.sh/uv/), a microphone.

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Download the speech models into `models/` (they are not stored in git):

   - Speech recognition: [vosk-model-small-ru-0.22](https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip) —
     unzip to `models/vosk-model-small-ru-0.22/`
   - Speech synthesis: [v5_6_ru.pt](https://models.silero.ai/models/tts/ru/v5_6_ru.pt) (Silero) —
     save as `models/v5_6_ru.pt`

3. Start Ada:

   ```bash
   uv run assistant-bot
   ```

## Tests

```bash
uv run pytest
```

The tests cover phrase forms, the coordinates cache and network errors
(the HTTP client is replaced with a fake, so the tests never go online).

## Where Ada is going

Ada is one assistant with many bodies: the brain lives on a server, and devices
connect to it.

- [ ] Timer — "поставь таймер на 5 минут"
- [ ] Music — play, pause, next track, volume
- [ ] Morning briefing — weather, news, music
- [ ] Short dialogue — Ada remembers what was said before
- [ ] Reminders and to-do list
- [ ] Face recognition — tells family members apart (local only, with consent)
- [ ] Server for Ada — FastAPI, Docker
- [ ] Physical device — ESP32 with a screen as Ada's face
- [ ] Offline knowledge base for when the network is down

## License

[MIT](LICENSE). The speech models are downloaded separately and keep
their own licenses.
