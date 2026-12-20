import logging

import httpx

class HinaiClient:
    BASE_URL = "https://mirror.hinamizawa.ai"

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30,
            headers={
                "User-Agent": "Osu-Map-Notifier/1.0"
            }
        )

    async def get_attributed_pp(self, beatmap_id: int, mods: str = "NM", mode: str = "osu"):

        if beatmap_id <= 0:
            raise ValueError("Invalid Beatmap id")

        url = f"{self.BASE_URL}/v3/osu/pp/{beatmap_id}/attributes"

        params = {
            "mods": mods,
            "acc": "100,99,97,95,",
            "mode": mode
        }

        
        response = await self.client.get(url, params=params)
        response.raise_for_status()


        data = response.json()

        return data

    async def get_pp_allMods(self, beatmap_id: int, mode: str = "osu"):
        
        if beatmap_id <= 0:
            raise ValueError("Invalid BeatmapSet id")
        
        url = f"{self.BASE_URL}/v3/osu/pp/{beatmap_id}/all"
        
        params = {
            "mode": mode
        }

        response = await self.client.get(url, params=params)

        if response.is_error:
            try:
                error_data = response.json()
            except ValueError:
                error_data = response.text

            raise RuntimeError(
                f"Hinamizawa API error {response.status_code}: {error_data}"
            )

        data = response.json()

        return data

    async def close(self):
        await self.client.aclose()