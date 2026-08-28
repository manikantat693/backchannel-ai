# Agent instructions — LOCAL ONLY (no Cloud Agents)

## Do NOT use Cloud Agents for this repo

The user runs everything on their **Windows laptop**. Cloud Agents:

- Cost Cursor tokens / API pricing
- Cannot access VB-Cable
- Cannot reach the user's phone at localhost

**Never** start servers or audio capture in a cloud VM for this project.

## What to do

1. Edit code in the repo
2. Tell the user to run on their machine:

```bat
setup.bat
run_live.bat
```

## What NOT to do

- Continue or recommend Cloud Agent / Background Agent sessions
- Suggest `main_demo.py` for the user (legacy dev only)
- Run `python backend/main.py` in a remote environment expecting it to work

## User's Cursor setup

- **File → Open Folder** (local clone)
- **Ctrl+I** → new chat on **This PC**
- Archive old chats labeled **Cloud** / **From Mobile**

## Entry point

| File | Role |
|------|------|
| `run_live.bat` | User starts here (Windows) |
| `backend/main.py` | Live VB-Cable capture |
