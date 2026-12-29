# VD-1.11 flow screenshots

Real screenshots of the running app (`xcrun simctl io … screenshot`) on a throwaway iPhone 17
simulator (iOS 27.2), driven with `idb`, following `features/verify-ios/SKILL.md`. Full size
1206 × 2622. The app was built ad hoc signed from an unchanged checkout; the simulator and the
stub were deleted afterwards. They belong to `docs/flows/configure-language-and-voice.html`.

| File | Screen | What it shows |
|---|---|---|
| `01-more-list-en-{light,dark}.png` | More | The 12-row list; Voices, Dialog model and Language are rows 4 to 6 |
| `02-language-default-en-{light,dark}.png` | Language | App and recording language pickers, defaults checked |
| `03-language-scrolled-en-light.png` | Language | Response language and the read-only "Active right now" block |
| `04-language-deutsch-tapped-returns-to-list-de-light.png` | More (German) | Right after tapping Deutsch: the UI is German and the Language screen is gone |
| `05-language-deutsch-selected-de-light.png` | Sprache | Language reopened in German with Deutsch checked |
| `06-voices-no-server-en-light.png` | Voices | No server saved: "Server unreachable" and a German error line |
| `07-voices-no-server-scrolled-en-light.png` | Voices | Per-event toggle and the closing note, below the fold |
| `08-voices-status-unknown-catalog-404-en-light.png` | Voices | Stub server saved: "Status unknown", "Server 404." |
| `09-voices-bearer-invalid-en-light.png` | Voices | Stub started with a token the app does not send: "Bearer invalid" |
| `10-voices-server-down-en-{light,dark}.png` | Voices | Stub stopped: "Server unreachable", "Netzwerk-Fehler: Could not connect to the server." |
| `11-dialog-model-apple-en-light.png` | Dialog model | Apple selected, one card |
| `12-dialog-model-gemma-idle-en-{light,dark}.png` | Dialog model | Gemma selected, not downloaded, Load model button |

## What the fixtures are

- The server states come from `features/verify-ios/stub_server.py` (default scenario; for 09 it ran
  with `--token`; for 10 it was stopped). The stub has no `/api/tts/voices` route, so 08 and 09 show
  its 404, not a real catalogue answer.
- This simulator has no Apple Premium voices, and the Piper models are not in the build (the
  Piper overlay was an empty stub), so the Piper rows are disabled. No selected or previewing row
  was captured.
- Tapping Load model on the Gemma card ended the app on the simulator (MLX needs Metal), so no
  loading, stalled, loaded or failed state exists here. Those are described from the source in the
  report.
- Dark screenshots exist for the main screens only.
