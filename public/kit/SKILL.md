---
name: lanlet-package-delivery
description: Build, test, update and hand off self-contained Web function packages for Lanlet; optionally compose owner-approved Android, Windows or Linux trial distributions.
---

# Lanlet package delivery

Deliver a file that a recipient can import, run offline, update and pass on. Start from deployable HTML, JavaScript and CSS, not a source repository. Bundle fonts, images, models, audio and notices locally. Do not add runtime CDNs or remote APIs to something described as offline.

Read [Function Package 1.0](spec/pack.md) first. Read [Host Service 1.0](spec/host.md) only when the app needs Relay/WebSocket or shared-file listing, upload and read. Read [distribution composition](distribution.md) before making a whole-client trial build. Check names, versions and hashes in the [source inventory](../catalog.json). Use the [live catalog](https://lanlet.org/catalog.json) for verified download URLs or obtain published files from the [official releases](https://github.com/lanlet/lanlet.github.io/releases). Product-source work starts at the [public Lanlet repository](https://github.com/lanlet/lanlet), whose README documents the tested Android, Windows and Linux builds.

## Build the Web app

Put `manifest.json` at the ZIP root:

```json
{"id":"friends.score","name":"Table score","version":"1.0.0","entry":"index.html"}
```

Keep the ID and browser-storage keys stable across updates. Use `localStorage` or IndexedDB for personal state. Host shared files are separate data. Do not put recipient data in the package.

With a verified creator CLI:

```sh
./lanlet pack dist friends.score-1.0.0.lanlet
./lanlet check friends.score-1.0.0.lanlet
./lanlet --data ./qa-a install friends.score-1.0.0.lanlet
./lanlet --data ./qa-a serve --port 0
```

Exercise the actual UI. Block internet access while keeping loopback available, reload, and verify every asset and main workflow. For Relay/WebSocket, use two independent browser contexts and test join, state sync, leave and reconnect. For shared files, test list, upload, read, Range download and the documented quotas. Never assume HTTPS-only browser APIs work on a plain local-network HTTP origin.

## Update, export, relay and remove

Keep the ID, increase the semantic version, install into the same QA library, and verify the visible update plus earlier browser state and Host shared files. The Host rejects a lower version or different bytes at the same version.

```sh
./lanlet --data ./qa-a install friends.score-1.0.1.lanlet
./lanlet --data ./qa-a export friends.score to-friend.lanlet
./lanlet check to-friend.lanlet
cmp friends.score-1.0.1.lanlet to-friend.lanlet
./lanlet --data ./qa-b install to-friend.lanlet
./lanlet --data ./qa-a remove friends.score
```

Export and directory downloads return the original package bytes. A second device may relay that file again; personal browser storage and Host shared files do not travel with it. Removal deletes Host-managed shared files for that installation. Browser storage cleanup depends on the browser. A later reinstall is a new installation and must not expose removed Host files.

## State real boundaries

Host Service currently documents a 1 GiB single-file limit, 4 GiB per package, 1000 shared files, two concurrent uploads, 64 WebSocket connections per package, 64 Ki UTF-16 message size and 100 messages per connection per second. Pack validation separately limits archive size, entries and expansion. Treat these as compatibility limits, not a promise that every older client implements every optional Host capability.

Deliver the file, full SHA-256, ID, version, offline/network requirements, tested client and OS, and rights/credits. Do not claim publication, signing, physical-device performance or interoperability beyond the recorded test.

## Whole-client and second-development work

Whole Android/Desktop composition is an owner-controlled product workflow, not a way to impersonate the official publisher. Follow [distribution composition](distribution.md). Phase 2 whole-client forks may start from the public MIT product source, run its tests and documented platform build, then replace the application identity, branding and signing configuration. Compatible independent implementations may instead use only the public ZIP, Host and Discovery specifications. Either path requires the publisher's own identity, signing material, rights notices and test evidence.
