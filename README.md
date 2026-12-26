# SKY

**Your personal AI command center.** SKY is being rebuilt from the ground up as a modular, privacy-first assistant for Windows PC and Android.

## Project layout

- `pc/` — Windows host and local API.
- `shared/ui/` — responsive dashboard shared by desktop and the future Android companion.
- `android/` — Android companion planning and setup notes.

## Current milestone: Foundation

The first milestone provides a local dashboard, a health/status API, and a safe settings store. It does **not** execute arbitrary shell commands, record camera footage, or send data to cloud services.

## Run on Windows

1. Install Python 3.10 or newer.
2. Open this repository folder in VS Code.
3. Open a terminal in the repository.
4. Run:

```powershell
python pc/sky_server.py
```

5. Open http://127.0.0.1:8765

No Python packages or API keys are required for the foundation.

## Privacy defaults

- Camera and microphone features are off and are not implemented in this milestone.
- The server binds to localhost only.
- Settings are stored locally in `pc/data/settings.json`.
- No telemetry, analytics, or background recording.
- No arbitrary command execution.

## Roadmap

1. Foundation dashboard and local API.
2. Secure Android pairing and companion controls.
3. Opt-in AI provider/local-model layer.
4. User-approved PC automations with previews and confirmations.
5. Smart-device integrations and opt-in room awareness.
6. Packaging, tests, and documentation.

SKY is a work in progress. Integrations will be added as individually testable modules, with permissions and clear on/off controls.
