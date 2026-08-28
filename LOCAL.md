# Backchannel AI — LOCAL ONLY

## Run the app (your laptop)

```bat
setup.bat
run_live.bat
```

Open **http://localhost:8000**

Sound: **Output** → VB-Cable speakers · **Input** → CABLE Output

---

## Cursor: avoid Cloud / Mobile agents (saves tokens)

The **Cloud** and **From Mobile** badges on an old chat mean that session ran on **Cursor's remote VM** — not that this repo requires cloud.

### Use local Cursor instead

1. **File → Open Folder** → your local `backchannel-ai` folder (clone on disk)
2. Press **Ctrl+I** → start a **new** Agent chat in the **Editor**
3. Pick **This PC** — never **Cloud**
4. **Do not continue** the old "Backchanel ai enhancements" cloud chat — archive it
5. Run `setup.bat` / `run_live.bat` yourself in Command Prompt

### Optional safety

- **Cursor Settings → Agents → Default Environment** → **This PC**
- **cursor.com/dashboard** → set Cloud Agents spend limit to **$0**

### This repo has NO cloud config

We removed `.cursor/environment.json` so Cursor won't offer a cloud VM setup for this project.

### Mobile app

Cursor on iPhone starts **cloud** agents. For this project, use **Cursor Desktop on your laptop** only.
