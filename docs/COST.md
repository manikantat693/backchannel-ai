# Cost guide for Backchannel AI

## Defaults (already applied)

| Lever | Choice | Why |
|-------|--------|-----|
| Claude model | **Haiku** (`claude-haiku-4-5-20251001`) | ~10–20× cheaper than Sonnet for short answers |
| Max tokens | **80** | Short phone answers |
| Local filter | Question cues only | Skip Claude when transcript has no question signal |
| Dedup window | **5 min** | Don't re-pay for the same question |
| Whisper | **tiny** (local) | Free; no cloud STT |
| Chunk length | **8s** | Fewer cycles → fewer API calls |

## Rough cost

- Whisper: **$0** (runs on your laptop)
- Demo without API key: **$0**
- With Haiku: often **well under $0.01 per answered question** (short prompts)

## Demo (free)

```bash
python3 backend/main_demo.py
# open http://localhost:8000
```

## Production (low cost)

```bash
# .env
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-haiku-4-5-20251001
WHISPER_MODEL_SIZE=tiny
MAX_ANSWER_TOKENS=80

python3 backend/main.py
```

Avoid Sonnet unless you need deeper answers — it raises cost a lot for this glance-at-phone use case.
