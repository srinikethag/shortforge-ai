# shortforge-ai

AI-powered short video generation engine (CLI). Generates 9:16 short videos with AI script, multi-language support (Hindi + Kannada), TTS, stock clips, and MoviePy-based assembly.

## Architecture

- **domain/** – Models and abstract provider interfaces (Strategy pattern)
- **providers/** – Implementations (stubs by default); config-driven selection
- **core/** – Workflow: primary-language-driven, then per-language TTS/stock/subtitle/assembly
- **config.py** – Configuration from environment
- **run.py** – CLI entrypoint

## Workflow (primary-language-driven)

1. First language in `config.languages` is **primary**.
2. Generate **topic** and **script** once in primary language (LLMProvider).
3. Translate primary script to other languages (TranslationProvider).
4. For **each language**: TTS → stock fetch → subtitles → video assembly → metadata JSON.
5. All outputs use a **job_id** (UUID) in paths to avoid collisions.

Content is consistent across languages (same story, translated).

## Run

```bash
# Default primary language: hindi (with config.languages from env or default hindi,kannada)
python run.py --language hindi

# Override output directory
python run.py --language hindi --output-dir ./out

# Set languages explicitly (first = primary)
python run.py --languages hindi,kannada
```

## Configuration

Environment variables (see `.env.example`):

- **Provider selection:** `LLM_PROVIDER`, `TTS_PROVIDER`, `TRANSLATION_PROVIDER`, `STOCK_PROVIDER`, `VIDEO_ASSEMBLER_PROVIDER`, `SUBTITLE_ENGINE_PROVIDER` (default: `base` = stub)
- **Paths:** `OUTPUT_DIR`, `TEMP_DIR`
- **Video:** `VIDEO_WIDTH`, `VIDEO_HEIGHT` (default 1080x1920)
- **Languages:** `LANGUAGES` (comma-separated; first = primary)

No global state; API keys from env when real providers are added.
