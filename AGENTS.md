# Working on the Lanlet website

The website builds with Python 3.12+ and the standard library. Start with the README. Keep the Chinese and English routes aligned and verify the full visitor path from a clean build. Run these checks from the repository root.

```sh
python3 tools/import-distribution.py --verify-metadata
python3 -m unittest discover -s tests -v
python3 tools/build_site.py
```

The catalog describes official software. Link software only to verified GitHub Releases. Keep installation files and private records out of Pages. Record the version, artifact digest and platform environment for product claims. Publish screenshots and recordings only within the applicable permission. Refer to LICENSE for the MIT text, LICENSING.md for its scope and exclusions, and SECURITY.md for private reports.

External agents making packs can start with public/llms.txt and the guides in public/kit/. Contributions to this repository follow CONTRIBUTING.md.
