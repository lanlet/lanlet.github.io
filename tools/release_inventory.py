"""One ordering for release staging, checksums and the Pages release gate."""


def release_records(catalog):
    return (
        catalog["downloads"]
        + catalog["packages"]
        + catalog["notices"]
        + [catalog["noticeBundle"]]
    )


def checksum_text(records):
    return "".join(f"{item['sha256']}  {item['assetName']}\n" for item in records)
