import re

def extract_beatmap_id(content: str) -> int | None:
    match = re.search(
        r"osu\.ppy\.sh/(?:beatmaps/(\d+)|beatmapsets/\d+#(?:osu|taiko|fruits|mania)/(\d+))",
        content
    )

    if match:
        beatmap_id = match.group(1) or match.group(2)
        return int(beatmap_id)

    return None

def extract_beatmapset_id(content: str) -> int | None:
    match = re.search(
        r"osu\.ppy\.sh/beatmapsets/(\d+)",
        content
    )

    if match:
        return int(match.group(1))

    return None


def get_mode_name(data: dict) -> str:
    modes = {
        "osu": "osu!standard",
        "taiko": "osu!taiko",
        "fruits": "osu!catch",
        "mania": "osu!mania"
    }

    mode = data.get("mode")
    return modes.get(mode, "Unknown")

def get_mode(data: dict) -> str:
    return data.get("mode", "osu")


def get_main_mode(data: dict) -> str:
    nominations = data.get("current_nominations", [])

    if nominations:
        rulesets = nominations[0].get("rulesets", [])

        if rulesets:
            rulesets = rulesets[0]
            if isinstance(rulesets, str):
                return rulesets
            return get_mode(rulesets)

    return "Unknown"