import logging

import httpx 

from .auth import OsuAuth

logger = logging.getLogger(__name__)

STATUSES = ("ranked", "qualified", "loved")
MAX_PAGES = 3
GAME_MODES = {
    0: "osu",
    1: "taiko",
    2: "fruits",
    3: "mania"
}


def filter_beatmaps_by_mode(beatmaps: list[dict], mode: int | None = None) -> list[dict]:

    if mode is None:
        return beatmaps

    return [
        beatmap for beatmap in beatmaps
        if beatmap.get("mode_int") == mode
    ]

class OsuClient:
    BASE_URL = "https://osu.ppy.sh/api/v2"

    def __init__(self, auth: OsuAuth):
        self.auth = auth
        self.http = httpx.AsyncClient(timeout=20)

    async def get(self, endpoint: str, params: dict | None = None) -> dict:
        token = await self.auth.get_token(self.http)

        response = await self.http.get(
            f"{self.BASE_URL}{endpoint}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            params=params
        )
    
        response.raise_for_status()

        return response.json()

    async def get_beatmap(self, beatmap_id: int) -> dict:
        return await self.get(f"/beatmaps/{beatmap_id}")

    async def get_beatmapsets(self, beatmapset_id: int) -> dict:
        return await self.get(f"/beatmapsets/{beatmapset_id}")

    async def get_beatmapsets_by_status(self, status: str) -> list[dict]:
        beatmapsets: list[dict] = []
        cursor: str | None = None

        for _ in range(MAX_PAGES):
            params={"s": status, "sort": "ranked_desc"}
            if cursor:
                params["cursor_string"] = cursor

            data = await self.get("/beatmapsets/search", params=params)
            beatmapsets += data.get("beatmapsets", [])

            cursor = data.get("cursor_string")
            if not cursor:
                break

        logger.info(
            "Статус %s: получено %s сетов",
            status,
            len(beatmapsets)
        )

        return beatmapsets


    async def get_latest_beatmapsets(self) -> list[dict]:
        unique: dict[int, dict] = {}

        for status in STATUSES:
            beatmapsets = await self.get_beatmapsets_by_status(status)

            for beatmapset in beatmapsets:
                unique[beatmapset["id"]] = beatmapset

        return list(unique.values())

    async def close(self) -> None:
        await self.http.aclose()