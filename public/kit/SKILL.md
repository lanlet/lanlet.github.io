---
name: lanlet-package-delivery
description: Create, test, upgrade and hand off an editable Web app as a Lanlet function pack with the published desktop CLI.
---

# Deliver the creator’s app

You are working in the creator’s project. Finish the job locally and reply in the creator’s language. Prefer their existing app. If they only supplied an idea, implement the smallest complete Web app that serves that purpose. Pick an observable action that proves it works. Ask only for a genuinely missing requirement, a previous pack needed for an upgrade, or permission to share. **Do not upload the project, publish a release or turn on network sharing by default.**

## Get the tools

1. Inspect the project, build notes, lockfile, licenses and existing Lanlet identity. Use the project's trusted production build or a self-contained HTML file. Keep every Host data library (`--data`) outside the Web output. Review all output files before packing, even if automated checks pass. Keep the Web output separate from source control, secrets, personal saves, source maps with private paths, dependency folders, test data and old packages. Bundle local copies of needed images, fonts, scripts, media and notices with permission. Rename a PWA manifest at `manifest.json` and repair its links. SSR, private keys and remote databases need a separate design. Identify any required network feature and test it separately, including failure without a connection.
2. Use an isolated work directory **outside** that output. Resolve relative guide links against https://lanlet.org/kit/ if you received a copy. Read [catalog.json](https://lanlet.org/catalog.json). In `downloads`, select `linux-cli` or `windows-cli` for x64. Use only its nonempty GitHub Releases `releaseUrl`, check the byte length and full SHA-256 against `bytes` and `sha256` before execution. On Linux save as `lanlet`, verify with `sha256sum`, then `chmod +x ./lanlet`. On Windows substitute `.\lanlet-windows-x64.exe` for `./lanlet` and use `Get-FileHash -Algorithm SHA256`. The Windows CLI is unsigned. Keep system protections enabled. Run `./lanlet version`. From inside the kit use `../lanlet` on Linux or `..\lanlet-windows-x64.exe` in PowerShell. These examples target CLI 0.4.7. If unavailable, use a compatible verified environment or report the missing runtime and what remains untested. A desktop GUI executable cannot substitute for this CLI.
3. Download [get-kit.js](https://lanlet.org/kit/get-kit.js) and [its checksum](https://lanlet.org/kit/get-kit.sha256.txt), verify the digest, inspect the source and run `node get-kit.js` with Node.js 20+. This writes a new `lanlet-kit/` containing editable examples, scenarios, guides and scripts. It never installs software. Alternatively fetch each `path` relative to [creator-files.json](https://lanlet.org/kit/creator-files.json), verify `sha256` and write its safe relative `file` in a fresh directory. The website holds some HTML as text. Use the `file` names locally. The counter source is in [example.md](example.md).
4. Work **inside** `lanlet-kit/`. Use absolute paths for your CLI, app and previous pack if elsewhere. First-time setup usually needs internet. Skip the browser download when `LANLET_CHROMIUM` is set to a working local Chrome/Chromium executable.

```sh
npm ci --prefix scripts --ignore-scripts --no-audit --no-fund
node scripts/node_modules/playwright/cli.js install chromium
```

## Deliver or update the actual project

Read the [pack contract](spec/pack.md). The entry and all local assets must be present with exact case. Build from the complete static directory. Use a single HTML input only if it contains everything. For a new app choose a stable, unique lowercase ID like `myclass.quiz`, name, semantic version and entry. Persist them for later builds. If given an ordinary ZIP, inspect it before extraction and reject unsafe entries. Use the folder that directly contains the HTML and assets. An extra enclosing folder hides the root entry. Keep a prior Lanlet file intact as the upgrade baseline. A successful check does not prove the page will render offline. Inspect external fonts, CSS, import maps, dynamic URLs, workers and transitive module imports. For Three.js keep the same compatible version of `three` and `three/addons/`, their relative directories and notices together. Exercise a real drag or interaction in a clean recipient profile without the network, with an explicit assertion on the changed scene. For gestures use a separate Playwright check in addition to the JSON steps. A formal manifest at the root looks like this.

```json
{"id":"myclass.quiz","name":"Quiz","version":"1.0.0","entry":"index.html"}
```

Create a scenario JSON **outside** the Web output. Replace the example actions and results with the real app's selectors and visible outcomes. Test at least one meaningful action and an independent recipient. Check reload for persistent apps. Each step has one key from `click`, `fill` (selector/value pair), `visible` (locator), `text` (visible substring), or `reload` (true). Without a scenario the report only verifies startup.

```json
{"first":[{"click":"#answers button:first-child"},{"text":"累计答对 1 次"},{"reload":true},{"text":"累计答对 1 次"}],"recipient":[{"text":"累计答对 0 次"},{"click":"#answers button:first-child"},{"text":"累计答对 1 次"}]}
```

First delivery, for a build without a Lanlet manifest. Omit identity flags when already present. The default entry is index.html.

```sh
node scripts/deliver.js ../dist ../quiz-1.lanlet --cli ../lanlet --id myclass.quiz --name Quiz --version 1.0.0 --scenario ../test-first.json
```

For an update keep the ID, origin, save keys and compatible data, raise the version and use **the last file actually sent**. Use a new output path. Use `before` to create a real save in the old version, `updated` to check the visible change and retained progress, and `recipient` to verify a clean start. Include a backup and tested migration before changing saved formats.

```sh
node scripts/deliver.js ../dist ../quiz-2.lanlet --cli ../lanlet --id myclass.quiz --name Quiz --version 1.1.0 --previous ../quiz-1.lanlet --scenario ../test-update.json
```

Check the exit code and JSON for `ok`, `verification: "scenario"`, the expected `phases`, SHA-256 and `reexport: "identical"`. The script exercises the real Host, checks its directory download, exports and installs the original bytes in a clean library and profile, then exports again. Stop your own earlier instance of this ID first. On failure read stderr, fix the source, rebuild and rerun. Do not overwrite the prior delivery or claim success from a ZIP check. Static reference checks and browser request blocking cover exercised paths only. Test computed asset paths, delayed loads, workers, all routes and real offline requirements separately. Browser interception alone cannot establish physical disconnection. On Linux where user and network namespaces are available, prepare dependencies first, then use `unshare -Urn sh` and `ip link set lo up` in that shell. Verify no external route, run the tests there and exit. See [offline and save checks](spec/delivery.md).

## Reproduce the examples or add nearby use

With the extracted kit and the CLI in its parent, these run unchanged on Linux. The two lesson versions use the same ID and save key. The supplied scenarios answer a question, check saved progress, then verify the next recipient starts at zero.

```sh
node scripts/deliver.js examples/astro-v1 lesson-1.lanlet --cli ../lanlet --scenario first.json
node scripts/deliver.js examples/astro lesson-2.lanlet --cli ../lanlet --previous lesson-1.lanlet --scenario update.json
```

Edit `examples/score/index.html` for a standalone counter. For the lesson change the question and scoring logic in `examples/astro/index.html` and `assets/quiz.js`. Give forks their own ID, including in `progressStore`, and keep the MIT notices. For a device change use the example's preview and explicit confirmation before replacing a save. Keep backups private.

For shared activity read [Host Service](spec/host.md) and [the multiplayer walkthrough](spec/multiplayer.md). CLI 0.4.7 supports WebSocket relay, shared files and original ZIP downloads from the directory. Use only on an authorized trusted network. Sharing exposes the selected app, its source ZIP and shared files. Provide the command to the creator. Start sharing yourself only when authorized. Use the actual ID from `check`.

```sh
../lanlet --data own install lesson-2.lanlet
../lanlet --data own serve --port 0 --share demo.astro
```

Use the printed LAN directory URL on the second device, never its own loopback address. Keep the host running and reachable. Directory and app use different ports. Exercise two isolated clients, late join, disconnect, reconnect and leave. A generic app needs its own sync logic. On 0.4.7 use **Download package** in the directory. In-app `/_lanlet/links` and `/_lanlet/package.zip` are unavailable. Use the new directory URL after restarting.

## Hand off the result

Return the actual .lanlet file and editable sources, ID, version, full SHA-256, permissions, credits, platform, network needs, tested actions, results and any gaps. Give the creator copyable commands with real filenames for their OS and a short note to forward. Include [打开方法](https://lanlet.org/docs/#open) or [recipient help](https://lanlet.org/en/docs/#open). Recipients need a compatible runtime, not the build tools. Use the same data directory, browser profile and origin for updates. Stop your Host before running another one for that ID on the same machine. Recheck the hash after export. Browser saves and shared files stay behind. A link needs a running host. A copy can be opened independently and passed on under the creator's terms.

```sh
../lanlet check ../quiz-2.lanlet
../lanlet --data library install ../quiz-2.lanlet
../lanlet --data library serve --port 0
# After Ctrl+C
../lanlet --data library export myclass.quiz for-friend.lanlet
../lanlet check for-friend.lanlet
```

For the full [distribution guide](distribution.md) or [public product source](https://github.com/lanlet/lanlet), use the separate owner and signing instructions. A pack needs no whole-client build, store submission or community account.
