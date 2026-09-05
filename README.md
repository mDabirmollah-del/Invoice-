# AI Video Orchestrator

A production-oriented MVP for the workflow in the seed architecture: a Python + n8n orchestrator that receives a short-form video topic, plans a script and visual prompts, generates media assets through provider adapters, assembles a timeline, runs automated QA, exports the result, and returns distribution links.

The repository originally described an invoice/memo product in Bengali. This scaffold replaces that placeholder with a runnable AI video automation foundation aligned with the requested architecture.

## Architecture

```text
User Command (Telegram / WhatsApp / Webhook)
        |
        v
Python FastAPI Orchestrator + n8n workflow
        |
        +--> Agent 1: Claude-compatible script + visual prompt provider
        +--> Agent 2: parallel media provider seam
        |       +--> ElevenLabs voiceover
        |       +--> Runway text-to-video scenes
        |       +--> Optional DALL-E/OpenAI static B-roll
        +--> Agent 3: FFmpeg/Python timeline assembly metadata
        |       +--> beat markers
        |       +--> captions
        |       +--> LUT/filter plan
        +--> Agent 4: automated QA and export gate
        +--> Distribution: cloud storage, YouTube, Buffer, GBP/email alert seams
```

## What is implemented

- **FastAPI service** with `/health`, `POST /videos`, and `GET /videos/{job_id}` endpoints.
- **CLI dry run** through `video-orchestrator "your topic"`.
- **Provider abstractions** for Claude, ElevenLabs, Runway, DALL-E/OpenAI, YouTube, Buffer, cloud storage, and alerting.
- **Mock mode** that creates deterministic placeholder assets and timeline files without external API calls.
- **Timeline builder** that writes `timeline.json`, `captions.srt`, beat markers, LUT/filter metadata, and a placeholder `final.mp4`.
- **Automated QA gate** for first-three-second motion score, vertical resolution, and bitrate thresholds.
- **n8n workflow sample** in `workflows/n8n-ai-video-orchestrator.json`.
- **FFmpeg render seam** in `scripts/render_with_ffmpeg.py` for converting `timeline.json` into a real render command.
- **Unit tests** for the orchestration happy path and JSON-ready serialization.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
cp .env.example .env
pytest
```

Run the API:

```bash
uvicorn video_orchestrator.api:app --reload
```

Create a video job:

```bash
curl -X POST http://127.0.0.1:8000/videos \
  -H 'Content-Type: application/json' \
  -d '{
    "topic": "winter HVAC maintenance tips",
    "audience": "homeowners",
    "tone": "urgent but helpful",
    "duration_seconds": 30,
    "include_static_broll": true
  }'
```

Run the CLI:

```bash
video-orchestrator "local bakery grand opening" --audience "nearby families" --include-static-broll
```

## Configuration

Copy `.env.example` to `.env` and fill provider keys when moving beyond mock mode.

| Variable | Purpose |
| --- | --- |
| `VIDEO_ORCHESTRATOR_MODE` | `mock` by default. Keeps local runs deterministic. |
| `VIDEO_ORCHESTRATOR_STORAGE_DIR` | Directory where job assets and render metadata are written. |
| `ANTHROPIC_API_KEY` | Claude script/prompt provider. |
| `ELEVENLABS_API_KEY` | Voiceover provider. |
| `RUNWAY_API_KEY` | Text-to-video scene provider. |
| `OPENAI_API_KEY` | Optional DALL-E/static B-roll provider. |
| `BUFFER_ACCESS_TOKEN` | Scheduling integration for Instagram Reels/TikTok via Buffer. |

## n8n integration

Import `workflows/n8n-ai-video-orchestrator.json` into n8n. The workflow accepts a seed topic through a webhook, posts it to the Python API, gates the response on QA, and returns export/distribution links.

Set this n8n environment variable when the API is not running on the default local Docker host:

```bash
VIDEO_ORCHESTRATOR_URL=https://your-orchestrator.example.com
```

## Production hardening checklist

1. Replace mock providers with concrete HTTP adapters in `src/video_orchestrator/providers/`.
2. Move `JobStore` from memory to PostgreSQL, Redis, or durable n8n execution storage.
3. Replace placeholder render output with the real `scripts/render_with_ffmpeg.py` implementation.
4. Use `ffprobe`, optical-flow scoring, and audio loudness checks for QA.
5. Store secrets in n8n credentials, AWS Secrets Manager, GCP Secret Manager, or Vault.
6. Add retry/backoff and idempotency keys for provider calls.
7. Add webhook callbacks for long-running Runway/voiceover jobs instead of synchronous execution.
8. Add OAuth flows for YouTube and Buffer distribution.

## Docker

```bash
docker build -t ai-video-orchestrator .
docker run --env-file .env -p 8000:8000 ai-video-orchestrator
```
