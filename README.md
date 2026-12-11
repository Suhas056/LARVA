# LARVA 🧠

[![Memory unit tests](https://github.com/Suhas056/LARVA/actions/workflows/python-tests.yml/badge.svg)](https://github.com/Suhas056/LARVA/actions/workflows/python-tests.yml)

**A local-first personal AI assistant for Windows, built with Python and Ollama.**

LARVA is an ongoing personal assistant project that combines local language-model interaction with practical desktop tools, voice input/output, web search, and persistent user-controlled memory.

## Features

- **Local LLM chat** using Ollama (configured for `qwen3:8b`)
- **Desktop app launching** with aliases and fuzzy name matching
- **Voice interaction** using microphone input, speech recognition, wake-word detection, and text-to-speech
- **Web search** for requests that need current or external information
- **Website opening** when explicitly requested
- **Screenshot capture** on explicit user command
- **Persistent SQLite memory** with save, search, list, and delete operations
- **Tool-calling workflow** with a bounded tool-call loop

## Architecture

The project is organized into focused Python modules:

| Module | Responsibility |
|---|---|
| `agent.py` | Main assistant loop, conversation/tool orchestration, and memory tool wrappers |
| `config.py` | Model, voice, wake-word, and matching configuration |
| `app_launcher.py` | Application discovery/opening and fuzzy matching |
| `find_apps.py` | Application-related discovery utilities |
| `voice.py` | Microphone capture, speech recognition, and wake-word detection |
| `speech_output.py` | Speech output |
| `memory.py` | SQLite-backed persistent memory |
| `web_search.py` | Web-search integration |
| `website_tools.py` | Explicit website-opening behavior |
| `system_tools.py` | Screenshot command detection and capture |

## Tech Stack

- Python
- Ollama — configured model: `qwen3:8b`
- SQLite
- SpeechRecognition, sounddevice, NumPy
- openWakeWord
- pyttsx3
- ddgs
- Pillow

## Requirements

- Windows desktop (the assistant's system prompt and app-launching workflow target Windows)
- Python installed
- [Ollama](https://ollama.com/) installed and running
- The configured model pulled locally
- Microphone and audio dependencies for voice features

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/Suhas056/LARVA.git
   cd LARVA
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\\.venv\\Scripts\\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Ensure Ollama is running and download the configured model:

   ```bash
   ollama pull qwen3:8b
   ```

5. Start the assistant using the project's entry point:

   ```bash
   python agent.py
   ```

## Demo Walkthrough

After setup and launching `python agent.py`, try these example commands in the assistant's text/command interface:

| Try saying/typing | What it demonstrates |
|---|---|
| `Open Notepad` | Application detection and launching |
| `Remember that I prefer Java for DSA` | Explicitly saving a user-requested memory |
| `What do you remember about Java?` | Searching saved memories |
| `List my saved memories` | Listing persistent memory entries |
| `Forget memory 1` | Deleting a specific memory by its ID (use an ID returned by LARVA) |
| `Take a screenshot` | Explicit screenshot capture; LARVA returns the saved local path |
| `Search the web for the latest Python release` | Invoking the web-search tool for external/current information |

These are example prompts for exercising the implemented tools, not screenshots or a claim that each command has been manually demo-tested on every machine. App availability, audio hardware, network access, and local configuration affect results.

### Voice and privacy note

The wake-word detector is configured for **Hey Jarvis**. Speech-to-text currently calls Google's `recognize_google` service, so voice transcription sends recorded command audio to Google for recognition; the assistant's Ollama chat model may run locally, but the complete voice path is not offline.

## Tests

The SQLite memory store and agent-facing memory tool wrappers have automated unit tests in `tests/`. These tests stub external voice/model/search integrations, so they do not require a microphone, live Ollama instance, or network access. Run them locally with:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs this command automatically on pushes and pull requests. The status badge at the top links to the workflow's run history. A green badge means the latest displayed workflow run passed; a red badge means it failed; a grey badge can mean no run has completed yet.

## Memory and Privacy

LARVA's memory is implemented with SQLite. On Windows, the database is stored under the user's `LOCALAPPDATA/LARVA/memory.db`; on other platforms, it falls back to `~/.larva/memory.db`.

The assistant's system instructions say to save memories only when explicitly asked, and provide tools to search, list, and delete saved memories. Local model use does not by itself guarantee that every dependency or web-search interaction is offline; web search is an external feature.

## Configuration

Edit `config.py` to adjust:

- Ollama model name
- Wake-word model and threshold
- Speech language and audio timing thresholds
- Fuzzy application matching thresholds

The current config uses `qwen3:8b`, wake-word model `hey_jarvis`, and speech language `en-IN`.

## Current Status / Limitations

- This is a personal project under active development, not a production-ready assistant.
- Voice and microphone features depend on local audio-device and package setup.
- App launching is Windows-oriented.
- Wake-word configuration currently specifies **“Hey Jarvis”**; update the model/config if you want a different wake phrase.
- Search requires an internet connection.
- The assistant's screenshot tool captures a local image path; its agent instructions indicate the image content is not passed to the LLM or an external service.

## Roadmap Ideas

- Expand automated test coverage to website, web-search, and voice-boundary behaviors
- Add a clear permission/confirmation layer for potentially disruptive desktop actions
- Improve cross-platform support and installation ergonomics
- Document a demo workflow with screenshots or a short video

## Author

[**Suhas056**](https://github.com/Suhas056)

---

*Built as a learning project exploring local LLMs, Python tooling, voice interfaces, and persistent assistant memory.*
