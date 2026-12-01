# Pig audio provenance

Stage03 uses excerpts from these four **CC0 1.0** field recordings. Each official Freesound page explicitly identifies Creative Commons 0; checked 2026-11-29. Public high-quality previews linked by those pages were downloaded without login or access restrictions. [License](https://creativecommons.org/publicdomain/zero/1.0/).

| Runtime clips | Recording and author | Public preview | Source excerpt (seconds) |
| --- | --- | --- | --- |
| `pig/snort.ogg` | [Pig - Snort 5 - 96kHz.wav — JarredGibb](https://freesound.org/people/JarredGibb/sounds/233162/) | [MP3](https://cdn.freesound.org/previews/233/233162_4056007-hq.mp3) | 0–1.02 |
| `pig/grunt-1.ogg`, `pig/grunt-2.ogg` | [pigs.wav — bruno.auzet](https://freesound.org/people/bruno.auzet/sounds/692838/) | [MP3](https://cdn.freesound.org/previews/692/692838_11519060-hq.mp3) | 1.04–1.98; 5.34–6.51 |
| `pig/sniff-1.ogg`, `pig/sniff-2.ogg` | [Animal_Pig_Grunt_Sniff — LamaMakesMusic](https://freesound.org/people/LamaMakesMusic/sounds/828616/) | [MP3](https://cdn.freesound.org/previews/828/828616_3012788-hq.mp3) | 0.28–2.13; 9.40–11.25 |
| `pig/breath-1.ogg`, `pig/breath-2.ogg` | [Pig Preagnant Snores — gibarroule](https://beta.freesound.org/people/gibarroule/sounds/365142/) | [MP3](https://cdn.freesound.org/previews/365/365142_6659813-hq.mp3) | 10.35–12.80; 14.10–16.20 |

Processing: mono, 24 kHz Ogg Vorbis quality 5; 90 Hz high-pass and 4.2 kHz low-pass; constant gain to approximate RMS targets of −24 dBFS (snort), −25 (grunt), −29 (sniff), −32 (breath), capped at 0.4 peak before fades; 45 ms fade-in and 120 ms fade-out. Exact gains and SHA-256 hashes are in `pig/clips.json`. No voice synthesis or looping. Playback uses subtle pitch variation, distance attenuation, stereo location, no immediate repeat within each pig/kind, and quiet gaps across vocal events. Original washing synthesis is unchanged.

Two historical `pen/sip-*` clips still lack verified provenance. The mobile distribution excludes them. Old `pen/oink-*`, `pen/sniff-*`, `pen/breath-*`, and `pig-grunt.ogg` are retained in historical source only and are not loaded by this build.

Historical `pig-grunt.ogg`: [Pig - Grunt 1 - 96kHz.wav — JarredGibb](https://freesound.org/people/JarredGibb/sounds/233169/), previously documented as CC0 1.0 and derived from its public preview.

## v1.0.1 action recordings

### Hoof steps

`pen/step-1.ogg` and `pen/step-2.ogg` come from **Horse steps on concrete** by **Luisa_Sanchez**. The publisher identifies it as **Creative Commons 0**, including commercial redistribution and modification. [Recording and license](https://freesound.org/people/Luisa_Sanchez/sounds/813382/) · [Published HQ preview](https://cdn.freesound.org/previews/813/813382_17552599-hq.mp3) · [CC0 1.0 text](https://creativecommons.org/publicdomain/zero/1.0/)

Source preview SHA-256 `afc5216be125142ba672fdd9a1abcd1f25fb02e0ea98ee4a05d28b8a596f4fca`. Each output captures an isolated 0.200-second hoof strike, converts it to mono 32 kHz Ogg Vorbis quality 5, filters at 75 Hz and 5.2 kHz, and fades 3 ms in and 49 ms out. Gain +17.4 and +21.6 dB respectively with peak limiting before encoding. Peaks and RMS were measured after Ogg decode with FFmpeg astats. Original runtime speed, filter, spatialization and trigger remain applicable.

| Output | Source excerpt (s) | Original RMS / peak dBFS | New RMS / peak dBFS | Output SHA-256 |
| --- | --- | --- | --- | --- |
| `pen/step-1.ogg` | 0.492–0.692 | −23.47 / −2.22 | −23.36 / −3.77 | `b63924bc81f3cde3cfb70765fe3b313949d82c2f716a33bd22d198839e359b63` |
| `pen/step-2.ogg` | 2.477–2.677 | −19.41 / −2.42 | −19.51 / −2.25 | `1c84c4b9f0ab8f8e20c0b2015e6a08420dfb7ed9d45b239cd3cc97e7ef821aa5` |

## Shake

Both replacements use **hand scrub soap squishy rub shake wet dog** by **Sauron974**, a field recording of rapid wet hand shakes and rubs which the author suggests for a dog shaking water off. The source was checked on 2026-11-30 (Shanghai local date) and is marked **CC0 1.0** by Freesound. [Official recording and license](https://freesound.org/people/Sauron974/sounds/361214/) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · [HQ preview used](https://cdn.freesound.org/previews/361/361214_152878-hq.mp3)

Source HQ MP3 SHA‑256 `2da2f397df5b79afa42699e55a9284060e4b6bc86260c01ba53500423dda7f63`.

| File | Excerpt in seconds | Processing | SHA‑256 |
| --- | --- | --- | --- |
| `pen/shake-1.ogg` | 25.600–26.470 | 12 ms fade-in, decay from 570 ms, +1.2 dB treble shelf at 1300 Hz, +8.9 dB gain with peak limiting | `8e9708bb0ecf5985dbb9da4754fa515b95face19b5d7fddfc2e5e6b247ba3751` |
| `pen/shake-2.ogg` | 41.440–42.310 | 12 ms fade-in, decay from 430 ms, +3.7 dB bass shelf at 110 Hz, +5.2 dB gain with peak limiting | `807390b64ea24421865abdb800724a0ea3c1d53810350cbfa8f3b1ba517677d0` |

Both retain original format (mono Ogg Vorbis, 32 kHz, 0.870 s). Full-band old/new RMS in dBFS was −28.1/−28.1 and −28.1/−28.4. Comparing the 180–5300 Hz band (the upper bound is the game's shake filter) gives −35.8/−36.4 and −37.0/−36.5 dBFS. Peak levels were −2.6/−2.8 and −3.0/−6.0 dBFS. The clips were selected for measured transient and spectral similarity rather than using the tested dry animal recording, which had less high-band energy. Audio playback was unavailable to the selecting agent.
