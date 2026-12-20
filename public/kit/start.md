# Make an app that a friend can keep

Two players can keep score on one phone. Give the counter to another pair and they can start their own game. You can build it in HTML and JavaScript or describe it to an AI agent. The [two-file example](example.md) has the page and manifest you need to start.

## Already have a web project?

Give Codex or Claude Code the project and any previously distributed pack. Try “Read https://lanlet.org/kit/SKILL.md and deliver this lesson for offline use. Check that my answer survives closing the app and updating it. A new recipient should start fresh and be able to send the app on. Give me the file, checksum and results.”

The [Agent instructions](SKILL.md) and [source index](https://lanlet.org/kit/creator-files.json) cover building, exercising and forwarding the actual file. Initial tool and browser setup usually needs internet. Recipients only need a compatible client. When a graphical download is unavailable, use a published desktop CLI. The lesson includes a local progress backup and an example of joining and reconnecting to a nearby classroom.

[Download the editable sources](https://lanlet.org/kit/get-kit.js), [verify the digest](https://lanlet.org/kit/get-kit.sha256.txt) and run `node get-kit.js` in a fresh directory with Node.js 20+. In `lanlet-kit/`, use `examples/score` for the static counter, `examples/astro-v1` and `examples/astro` for the two lesson versions. Substitute the example folder, ID and version in the commands below. Keep the license and choose a new ID for a fork.

## Get the tools

Choose `linux-cli` (Linux x64) or `windows-cli` (Windows x64) in the [live catalog](https://lanlet.org/catalog.json). The releaseUrl for a published file leads to its authorized download. You can also match the asset name in the [source inventory](https://github.com/lanlet/lanlet.github.io/blob/main/public/catalog.json) to the file on [GitHub Releases](https://github.com/lanlet/lanlet.github.io/releases).

Verify the full SHA-256 before running the tool. On Linux, use `sha256sum lanlet-linux-x64`, save the verified executable as `lanlet` in a fresh working directory and run `chmod +x ./lanlet`. On Windows, use `Get-FileHash .\lanlet-windows-x64.exe -Algorithm SHA256` in PowerShell. In the Linux commands below, Windows users can substitute `.\lanlet-windows-x64.exe` for `./lanlet` and compare hashes with `Get-FileHash`.

Without the CLI, you can build the two-file example using Python. From its `app/` directory, run `python3 -m zipfile -c ../example.score-button-1.0.0.lanlet manifest.json index.html`, then `python3 -m zipfile -t ../example.score-button-1.0.0.lanlet`. Include any other assets at their original relative paths. Test import and use with the intended Lanlet version.

## Build and run

1. Put your deployable HTML, scripts, styles, offline assets and any required notices in `app/`. Bundle dependencies locally. Place a file named `manifest.json` directly inside it. Give your own creation its own ID.

   ```json
   {"id":"friends.score","name":"Table score","version":"1.0.0","entry":"index.html"}
   ```

2. Build a standard ZIP and start a private Host. `--port 0` selects a free directory port. When using the source example, substitute its own ID.

   ```sh
   ./lanlet pack app friends.score-1.0.0.lanlet
   ./lanlet check friends.score-1.0.0.lanlet
   ./lanlet --data library-a install friends.score-1.0.0.lanlet
   ./lanlet --data library-a serve --port 0
   ```

3. Open the printed directory URL, then the app. Exercise the main action. Keep loopback connected, block external requests in the browser and reload. Check the saved state and that every required resource loaded locally. Use localStorage or IndexedDB for device-specific state, with storage keys stable across app updates. For a shared activity, one device can host the app while a second reaches it over the same local network. Test with two separate browser sessions. Consult the [Host Service spec](spec/host.md) before adding shared files or WebSockets.

4. Stop the Host with Ctrl+C. Keep the ID, bump the version to `1.0.1`, make a visible change and repeat pack/check/install with a new file name into `library-a`. Restart the Host. Open the same app URL again and confirm the earlier state survives. Stop the first Host before starting another Host for the same ID on this machine.

5. Stop the Host, then export and test delivery into a fresh library and browser profile.

   ```sh
   ./lanlet --data library-a export friends.score to-friend.lanlet
   ./lanlet check to-friend.lanlet
   cmp friends.score-1.0.1.lanlet to-friend.lanlet
   ./lanlet --data library-b install to-friend.lanlet
   ./lanlet --data library-b serve --port 0
   ```

6. Hand the file directly to a friend, or distribute it through your own website, GitHub or another channel you choose. You set the terms for your own work, including whether to charge. Include the hash, ID, version, rights/credits, network needs and tested platform. A recipient with Lanlet installed on Android opens the file, confirms import, and launches the app. If the file opener does not list Lanlet, save it and choose it in Lanlet’s app library. The recipient starts with their own data. ZIP-compatible channels can carry the identical bytes with a `.zip` name.

## For developers and agents

Agents can follow the [pack delivery workflow](SKILL.md). To build a compatible implementation, use the open pack, Host and discovery specifications in the [distribution guide](distribution.md). To adapt the client itself, run `git clone https://github.com/lanlet/lanlet.git` and follow the [product README](https://github.com/lanlet/lanlet) for the Android, Windows and Linux builds. Give a distributed fork its own identity, branding and signing configuration.

[Specification license](LICENSE.txt) · [Package specification](spec/pack.md) · [Manifest field schema](manifest.schema.json) · [简体中文](start.zh.md)
