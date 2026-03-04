# Insight Engine — Windows Setup Guide

## What this is
A local web app that runs on your Windows PC. You paste saved video links (YouTube Shorts, Instagram Reels), it fetches transcripts, and Claude AI extracts structured insights, compares videos, and synthesizes the best methods.

---

## One-time setup (takes ~10 minutes)

### Step 1 — Install Python
1. Go to **https://python.org/downloads**
2. Download Python 3.11 or newer
3. Run the installer
4. ⚠️ **IMPORTANT**: On the first screen, check **"Add Python to PATH"** before clicking Install

To verify it worked, open Command Prompt (search "cmd" in Start menu) and type:
```
python --version
```
You should see something like `Python 3.11.x`

---

### Step 2 — Put the files somewhere
Put the `insight-engine` folder somewhere easy to find, like:
```
C:\Users\YourName\Desktop\insight-engine\
```

---

### Step 3 — Install dependencies
Open Command Prompt and run:
```
cd C:\Users\YourName\Desktop\insight-engine
pip install -r requirements.txt
```
This installs Flask, the YouTube transcript library, Instagram downloader, and the Anthropic SDK. Takes 1-2 minutes.

---

### Step 4 — Add your Anthropic API key
1. Copy `.env.example` and rename the copy to `.env`
2. Open `.env` in Notepad
3. Replace `your_anthropic_api_key_here` with your actual key
4. Get your key at: **https://console.anthropic.com/**

Your `.env` should look like:
```
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx
INSTAGRAM_USERNAME=
```

---

### Step 5 — Instagram login (optional, one-time)
If you want to auto-fetch Instagram post captions (not required — you can always paste them manually):

1. Create a **burner Instagram account** (recommended so your main account isn't at risk)
2. In Command Prompt, from the insight-engine folder, run:
```
python instagram_login.py
```
3. Enter the burner username and password
4. Done — a session file is saved locally. Your password is NOT stored.

> You only need to redo this if Instagram logs out the session (usually every few weeks).

---

## Running the app (every time)

Open Command Prompt and run:
```
cd C:\Users\YourName\Desktop\insight-engine
python app.py
```

Then open your browser and go to: **http://localhost:5000**

---

## Make a launch shortcut (optional)
Create a file called `launch.bat` in the insight-engine folder with these contents:
```
@echo off
cd /d C:\Users\YourName\Desktop\insight-engine
python app.py
pause
```
Double-click it anytime to start the app. Change the path to wherever you put the folder.

---

## How to use it

1. **Save links** throughout the day — use your phone's Notes app, Telegram saved messages, anything
2. At home/office, open the app (run `python app.py`, go to localhost:5000)
3. Paste your links into the video cards
4. For Instagram: paste the post caption in the text box below the URL
5. For YouTube: transcript is fetched automatically
6. Set your topic (e.g. "dopamine detox", "morning routine", "managing anxiety")
7. Toggle which analysis sections you want
8. Hit **Run Analysis**
9. Read results in the browser, copy, or download as a Markdown file
10. All reports are saved to the `outputs/` folder automatically

---

## Troubleshooting

**"python is not recognized"**
→ Python wasn't added to PATH. Reinstall Python and check the "Add to PATH" box.

**"pip is not recognized"**
→ Same issue. Reinstall Python with PATH option checked.

**YouTube transcript error**
→ Some videos have captions disabled. Paste content manually using the caption box.

**Instagram fetch fails**
→ Run `python instagram_login.py` again to refresh the session.
→ Or just paste the caption manually — it's only a few seconds.

**"No module named flask"**
→ Run `pip install -r requirements.txt` again from inside the insight-engine folder.

---

## File structure
```
insight-engine/
├── app.py                  ← main server (run this)
├── fetchers.py             ← YouTube + Instagram logic
├── analyzer.py             ← Claude analysis prompts
├── requirements.txt        ← Python packages to install
├── .env                    ← your API keys (fill this in)
├── .env.example            ← template for .env
├── instagram_login.py      ← run once for Instagram auth
├── launch.bat              ← optional double-click launcher
├── templates/
│   └── index.html          ← the web UI
└── outputs/                ← saved reports land here
```
