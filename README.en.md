# Shakudokei

[日本語](README.md) | **English**

A slim Windows panel that keeps its own strip at the edge of the screen and shows how much of your AI plan limits you have used.

![The panel, and the details shown when the mouse rests on a card (sample figures)](docs/panel-en.png)

- The number in a ring is the **percentage used**. The white tick shows **how much of the period has passed**. The limit resets at the time below the ring.
- Rings are normally silver. Orange means you are using it fast or little is left, red means the limit is reached.
- The panel reserves its own strip like the taskbar does, so it never covers your windows.

> An unofficial tool made by an individual. It is not affiliated with, endorsed or sponsored by Anthropic, OpenAI, Google or Sakana AI. Service names are trademarks of their owners. Free, with no warranty: please read the [disclaimer](#disclaimer) before you use it.

The name (尺時計, say "shah-koo-doh-kay") comes from a tall, narrow Japanese clock of the Edo period. It hung on a pillar or wall, and a pointer moving down a scale showed the time.

## Supported services

| Service | How the figures get in | What you need | Officially documented | Good to know |
|---|---|---|---|---|
| Claude (5-hour and weekly) | Automatic, after each response of Claude Code. Also every 5 minutes: while a Claude Code session is open in the desktop app, or at any time with the terminal version | Claude Code (desktop app 2.1.286 or later, or terminal version 2.1.287 or later) and a subscription plan. The chat alone is not enough | In part. The way it is read every 5 minutes in the desktop app is not documented, and the form of the terminal version's answer is called experimental | If this changes without notice, the figures may update only when Claude Code responds |
| Codex | Automatic, every 5 minutes and after use | Codex, signed in | Yes | Can stop working when Codex changes |
| Antigravity (5-hour and weekly, for Gemini and for Claude / GPT) | Automatic, after you use it (at most every 5 minutes and 40 times a day). You can also type the figures | Google's `agy` (Antigravity CLI) 1.5.22 or later, signed in to the same account as Antigravity. The desktop app alone is not enough | The command: yes. Whether other apps may run it is not clearly stated | If Google judges that its terms were broken, **you can lose access to Antigravity** |
| Sakana AI (5-hour and weekly), **experimental** | Automatic, every 10 minutes. You can also type the figures | An API key and a subscription plan. Pay as you go shows only the balance | No. Sakana AI's own software uses the same address, but the public documents do not list it | It can stop working without notice, and **your account could be suspended**. Tried only on the author's own PC and plan, so it may not work on yours |
| Gemini, ChatGPT | You type what the official page shows | Nothing | There is no official way to read them automatically | — |

As of 27 December 2026. Everything is off at first, and only what you choose runs.

## Getting started

1. Install Python 3.14 or 3.15 with the "Windows installer (64-bit)" from [python.org](https://www.python.org/downloads/windows/). Skip this if you already have 3.12 or later.
2. Download `Shakudokei-1.0.0.zip` from [Releases](../../releases/latest), right-click it and choose "Extract All".
3. Double-click `shakudokei.pyw` in the extracted folder.
4. Switch on the services you use and press "Start". Gemini and ChatGPT appear when you press "Add…". Antigravity and Sakana AI first open a window that explains what happens. Read it, then choose automatic or typing.
5. If you chose Claude, open a **new session** in Claude Code. In a session that is already open, typing `/reload-plugins` does the same. If nothing appears, send one message there. If you have the terminal version and are signed in there, the figures appear by themselves.
6. For a service you type by hand, double-click its card and enter the figures. The reset time can be written like `17:00` or `12/30 07:00` (month/day).

Refresh, settings and quit are under `•••` at the bottom of the panel. You can change the services later in the settings. Drag cards to change their order.

**To open it with Windows:** press `Windows` + `R`, type `shell:startup`, and put a shortcut to `shakudokei.pyw` in the folder that opens. Shakudokei never adds itself there.

## What it reads, writes and contacts

Shakudokei itself uses the network only with Sakana AI set to automatic. It then contacts `https://api.sakana.ai/v1/usage` and nothing else, and sends only your API key and the name and version of Shakudokei. There is no telemetry and no update check. When Claude Code, Codex and `agy` are asked for the usage, they contact Anthropic, OpenAI and Google with their own sign-in.

Apart from the Sakana AI key you enter, it reads no passwords and no sign-in data.

| | Reads | Writes | Starts |
|---|---|---|---|
| Always | Its own settings, and whether each program is installed | `~/.shakudokei/` (settings, typed figures, error log) | Nothing |
| Claude | The figures it received, and the value of `disableAllHooks` in the `settings.json` of Claude Code | `~/.shakudokei/claude.json` (percentages and reset times) and `~/.claude/skills/shakudokei-link/` (the small add-on for Claude Code that writes them). A temporary work folder for Claude Code, deleted after every request | `claude -p /usage`, if you have the terminal version (2.1.287 or later; `claude --version` is run first). Claude Code may renew its own sign-in |
| Codex | The times of its log files. Only when Codex gives no figures, the usage part of those logs | A temporary work folder. It can hold conversation titles, so it is deleted after every request | `codex app-server` |
| Antigravity | The times of the conversation files in `~/.gemini` (they are not opened), and when you last touched this PC | `~/.shakudokei/antigravity.json` (percentages and reset times, when and how often `agy` was run) | `agy usage --json` |
| Sakana AI | The saved API key | `~/.shakudokei/sakana.key` (your API key, encrypted by Windows) and `sakana.json` (when it was last asked) | Nothing |

- No question is sent to any AI.
- Encryption does not protect the API key from other programs of the same Windows user. A separate key just for Shakudokei is best.
- The whole program is one readable file, [`shakudokei.pyw`](shakudokei.pyw), and uses only the Python standard library. The exact list is at the top of that file.

For Antigravity and Sakana AI, no document was found that clearly allows other apps to read the figures automatically. If you do not want the risk, type them by hand.

## When figures are missing or old

- **Claude:** open a new session in Claude Code, or type `/reload-plugins` in one that is open. If nothing appears, send one message there, and update Claude Code if it is old. With only the desktop app, "Refresh now" does not change the Claude figures.
- **Codex:** if it says "Sign in needed", open Codex and sign in. If Codex is not found, press "Choose file…" in the settings.
- **Antigravity:** when the figures could not be updated, the card shows the reason and their age. If it says "Needs agy", install `agy` as [Google describes](https://antigravity.google/docs/getting-started/?tab=cli), run it once and sign in. Then right-click the card and choose "Check again".
- **Sakana AI:** if it says "Check the key", right-click the card and enter a key again. If it keeps saying "No connection", a company proxy may be the reason. Connections through a proxy are not supported.
- **Use on the web or on a phone** shows up with the next update.
- **Your security software blocks it:** do not force it through. Please open an [issue](../../issues) with the name of the software and its message.

## Removing it

Choose `•••` > "Settings…" > "Remove everything and quit", then delete the extracted folder. Your Sakana AI key still exists at Sakana AI. If you no longer need it, delete it on the [key page](https://console.sakana.ai/api-keys).

## Tested on, and limits

- Tested on Windows 11 with Python 3.14. Windows 10 and other Python versions have not been tested yet.
- The panel appears on the main display only.
- If you change the display scaling while it runs, open it again.

## Disclaimer

- This software is free and comes with **no warranty**. Whether you use it is your own decision and at your own risk.
- To the extent the law allows, the author is not liable for any damage caused by using it or by being unable to use it. This includes suspended or limited accounts, wrong figures, lost data and charges.
- The figures are a guide only. Check the official page of each service for the exact values.
- The terms of each service can change. Please check the current terms yourself before you use this app.
- Fixes, answers and further updates are not promised.

The formal terms are those of the [MIT License](LICENSE).

## Questions and bugs

Please use [Issues](../../issues). Before you attach a picture or a log, check that it shows no names or conversations.

## Acknowledgements

I could not have made Shakudokei on my own. It exists because these people generously shared what they had worked out. Thank you, thank you, thank you!

- **Sakana AI** — publishing [SakanaCode](https://github.com/SakanaAI/SakanaCode) was a huge help! It showed me how the usage can be read. When my own numbers appeared on the screen, I went "Ohh!"
- **wassim-azi** — thank you for writing up Antigravity's `agy usage` command in [agy-powerline](https://github.com/wassim-azi/agy-powerline/issues/328). "There's something that handy?!" It made my day.
- **gusto03** — your report in [agent-guild](https://github.com/oddessentials/agent-guild/issues/320) helped me so much. I am in awe that someone looked into Antigravity's usage figures in such detail and wrote it all down.
- **steipete** — [CodexBar](https://github.com/steipete/CodexBar) was showing AI usage long before my little panel. You even keep careful notes on how it works, and I learned a lot from them.

Thanks to you all, I have the tool I wanted. Every time I glance at the edge of my screen, it makes me a little happy.

## License

[MIT](LICENSE)
