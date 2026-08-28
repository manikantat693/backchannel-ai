# Agent instructions — local-only project

## Do NOT run in cloud

This repository is **local-machine only**. Cloud agent VMs have:

- No VB-Cable / BlackHole
- No PortAudio access to the user's meeting audio
- No meaningful way to test live capture

**Never** start `main.py`, `main_demo.py`, or `setup.bat` in a cloud environment expecting it to work for the user.

## What agents should do

- Edit code, docs, and scripts
- Commit and push to GitHub
- Tell the user to run on **their laptop**:
  - Windows: `setup.bat` then `run_live.bat`
  - macOS: `./setup.sh` then `./run_live.sh`

## What agents should not do

- Run long-lived servers in cloud to "demo" the app
- Assume `localhost:8000` on the VM is reachable from the user's phone
- Use `main_demo.py` as the primary path (legacy dev fallback only)

## User's machine

- OS: Windows with VB-Cable installed
- Input device: `CABLE Output (2- VB-Audio Virtual Cable)`
- Output must route to VB-Cable for system audio capture

## Entry points (local)

| File | Role |
|------|------|
| `backend/main.py` | **Production** — live system audio |
| `backend/main_demo.py` | Legacy — no hardware; not for user testing |
| `run_live.bat` | User starts here (Windows) |
