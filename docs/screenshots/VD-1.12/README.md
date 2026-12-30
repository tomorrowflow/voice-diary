# VD-1.12 flow screenshots

Real screenshots of the running app (`xcrun simctl io … screenshot`) on a throwaway iPhone 17
simulator (iOS 27.2), driven with `idb`, following `features/verify-ios/SKILL.md`. Full size
1206 × 2622. The app was built ad hoc signed from an unchanged checkout; the simulator was deleted
afterwards. They belong to `docs/flows/configure-capture.html`. Every file is English unless its name
says `de`; every file is light unless its name says `dark`.

| File | Screen | What it shows |
|---|---|---|
| `01-more-list-en-{light,dark}.png` | More | The 12-row list; Permissions, Wake word and Lock screen are rows 7 to 9; Danger zone is partly under the tab bar |
| `02-permissions-not-requested-en-{light,dark}.png` | Permissions | Both cards "Not requested yet", each with a primary Request access button |
| `03-permissions-mic-system-prompt-en-light.png` | Permissions | The microphone system dialog over the screen |
| `04-permissions-mic-denied-speech-not-requested-en-{light,dark}.png` | Permissions | Microphone "Denied" with an outline Change in iOS Settings button; speech still not requested |
| `05-permissions-change-in-ios-settings-opens-settings-app-en-light.png` | iOS Settings | Right after tapping Change in iOS Settings: the Settings app root, with a "Voice Diary" back link in the status bar |
| `06-wakeword-default-en-{light,dark}.png` | Wake word | Toggle on, German "Downloading", English "Installed", the five-step asset instructions |
| `07-wakeword-scrolled-test-and-settings-buttons-en-light.png` | Wake word | Scrolled: the Test and Open iOS Settings buttons, below the fold on the unscrolled screen |
| `08-wakeword-test-speech-system-prompt-en-light.png` | Wake word | Test tapped with speech recognition never asked: the system dialog over the button, which reads "Testing…" |
| `09-wakeword-test-result-speech-denied-en-light.png` | Wake word | After Don't Allow: both languages "No permission" (scrolled) |
| `10-wakeword-speech-denied-toggle-still-on-en-{light,dark}.png` | Wake word | Same state at the top: both languages "No permission", toggle on, caption "Wake word is on." |
| `11-wakeword-toggled-off-speech-denied-en-{light,dark}.png` | Wake word | Toggle off: caption "Wake word is off. Keep tapping the arrow…" |
| `12-lockscreen-default-off-en-{light,dark}.png` | Lock screen | Show paused session, off (the default) |
| `13-lockscreen-toggled-on-en-{light,dark}.png` | Lock screen | Toggle on, caption changes |
| `14-permissions-mic-allowed-speech-not-requested-en-light.png` | Permissions | Microphone "Allowed" with a disabled "Already granted" button |
| `15-permissions-speech-system-prompt-en-light.png` | Permissions | The speech recognition system dialog |
| `16-permissions-both-allowed-en-{light,dark}.png` | Permissions | Both "Allowed", both buttons "Already granted" |
| `17-wakeword-test-result-both-installed-en-light.png` | Wake word | Speech allowed, Test run: both languages "Installed" (German read "Downloading" before) |
| `18-more-list-de-light.png` | Mehr | German UI: "Lock screen" and "Diagnostics" rows stay English |
| `19-permissions-both-allowed-de-light.png` | Berechtigungen | German UI: title and footer German, both cards English |
| `20-wakeword-de-light.png` | Wake-Word | German UI: title, cards and one paragraph German; pills, toggle caption and the five steps English |
| `21-lockscreen-on-de-light.png` | Lock screen | German UI: whole screen English |
| `22-permissions-mic-not-requested-speech-denied-en-light.png` | Permissions | Speech "Denied", microphone not requested |
| `23-permissions-mic-allowed-speech-denied-en-{light,dark}.png` | Permissions | Microphone "Allowed", speech "Denied" |

## What the fixtures are

- Fresh simulator, app built from the unchanged tree. Before the first launch the two first-run
  flags `onboarding.serverSetup.done.v1` and `onboarding.permissionPriming.done.v1` were set to
  `true` with `xcrun simctl spawn … defaults write`, so the app opens on the Evening tab and no
  permission is answered yet. The first-run Server and Permissions screens are another journey.
  Without the flags the first-run priming would have answered the permissions before this journey
  starts.
- 01 to 13 are the first run: microphone Don't Allow on the Permissions screen (03, 04), speech
  Don't Allow on the dialog raised by Wake word → Test (08 to 11).
- 14 to 21 are a second run after `xcrun simctl privacy … reset all com.tomorrowflow.voice-diary`
  and a relaunch: both permissions Allow through the system dialogs. 18 to 21 were taken after
  choosing Deutsch under More → Language; it was set back to System afterwards.
- 22 and 23 are a third run after another reset: speech Don't Allow, then microphone Allow.
- The Lock screen setting (on) and the Wake word setting (off) survived the relaunch (checked in
  the app).
- No server was set up and no stub server ran: nothing on this journey calls the server.

## What they do not show

- Restricted: the speech card's "Restricted" state needs a device under Screen Time or an MDM
  profile. It is read from `PermissionsView.swift`.
- The Permissions button's busy spinner: it is behind the system dialog while the request runs
  (03 and 15 show the dialog), and gone when the dialog is answered.
- Wake word with no dictation asset: this simulator reports an English asset (and a German one
  after Test), so the disabled toggle and its "No dictation asset installed yet" caption never
  appeared. The pills "Not installed", "Unavailable" and "Test timed out" did not appear either.
- iOS Settings on a device: the simulator opens the Settings root (05), not the app's page.
- What the Lock screen toggle changes (a Live Activity banner while a session is paused) and what
  the Wake word toggle changes (the listening window in the walkthrough): both need a physical
  iPhone.
