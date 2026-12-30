# OmniAgent-AI
Multilingual AI assistant with LangGraph, Groq, FastAPI, Supabase, Android automation, voice commands and AI vision.

Project scaffold for the OmniAgent-AI application.

## Running the Android Appium control test

The test requires an authorized Android device, ADB on `PATH`, and an Appium
server with the UiAutomator2 driver installed. On Xiaomi devices, enable
**Install via USB** and **USB debugging (Security settings)** in Developer
options, keep the phone unlocked, and approve Appium's helper-app installation
prompts on the first run.

In one PowerShell window, start the Appium server:

```powershell
appium --address 127.0.0.1 --port 4723
```

In a second window, from the project root, install the Python dependencies and
run the test:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
python .\tests\test_appium.py
```

Follow the test prompts to interact with Android Settings on the device.

## Gmail read access

The assistant can read recent Gmail messages after an explicit approval.
It requests only the read-only Gmail scope; it cannot create drafts or send
email.

1. Enable the Gmail API in your Google Cloud project and create an OAuth
   client ID for a Desktop app.
2. Configure the OAuth consent screen for the scope
   `https://www.googleapis.com/auth/gmail.readonly`.
3. Download the OAuth client JSON. In PowerShell, create the local
   credentials directory:

   ```powershell
   New-Item -ItemType Directory -Force .\credentials
   ```

4. Save the downloaded file as
   `C:\OmniAgent-AI\credentials\credentials.json`.
5. Start the assistant and approve a Gmail read task. Complete the browser
   sign-in; `credentials\token.json` is created after successful login.

OAuth credentials and tokens are ignored by Git. Never commit or share them.
