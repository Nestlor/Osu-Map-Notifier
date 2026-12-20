import discord 


EMBED_COLOR = discord.Color.from_rgb(255, 102, 171)
MAX_DIFFICULTIES = 5


def build_beatmapset_embed(data: dict) -> discord.Embed:
    beatmapset_id = data["id"]


    mode_names = {
    "osu": "osu!standard",
    "taiko": "osu!taiko",
    "fruits": "osu!catch",
    "mania": "osu!mania",
    }

    beatmaps = data.get("beatmaps", [])

    modes = list(dict.fromkeys(
        mode_names.get(beatmap.get("mode"))
        for beatmap in beatmaps
    ))

    mode_name = ", ".join(modes)

    embed = discord.Embed(
        description=(
            f"**{data.get('artist')} - {data.get('title')}**\n\n"
            f"[Maplink](https://osu.ppy.sh/beatmapsets/{beatmapset_id})\n"
            f"Mapper: [{data.get('creator')}]"
            f"(https://osu.ppy.sh/users/{data.get('user_id')})\n"
            f"Status: {data.get('status')}\n"
            f"Mode: {mode_name}"
        ),
        color=EMBED_COLOR
    )

    embed.set_image(
        url=f"https://assets.ppy.sh/beatmaps/{beatmapset_id}/covers/cover.jpg"
    )

    embed.set_footer(text=f"Beatmapset ID: {beatmapset_id}")
    
    beatmaps = sorted(
        data.get("beatmaps", []),
        key=lambda b: b.get("difficulty_rating") or 0,
        reverse=True
    )
    
    for beatmap in beatmaps[:MAX_DIFFICULTIES]:
        stars = beatmap.get("difficulty_rating") or 0
        minutes, seconds = divmod(beatmap.get("total_length") or 0, 60)

        embed.add_field(
            name=f"🪙{beatmap.get('version')} - {stars:.2f}★",
            value=(
                f"**AR:** {beatmap.get('ar', 0)} ▸ "
                f"**OD:** {beatmap.get('accuracy', 0)} ▸ "
                f"**HP:** {beatmap.get('drain', 0)} ▸ "
                f"**CS:** {beatmap.get('cs', 0)} ▸ "
                f"**Length:** {minutes}:{seconds:02d} ▸ "
                f"**Max Combo:** {beatmap.get('max_combo') or 0}x "
            ),
            inline=False
        )

    return embed


def build_pp_beatmapset_embed(data: dict, result: dict, mods: str, mode: str) -> discord.Embed:
    mod_list = [mods[i:i + 2] for i in range(0, len(mods), 2)]
    mods = "".join(dict.fromkeys(mod_list))
    
    beatmap_id = data["id"]
    beatmapset_id = data["beatmapset_id"]

    beatmapset = data.get("beatmapset", {})

    diff_attributes = result.get("difficulty_attributes")

    performance = result.get("performance_attributes", {})

    pp_lines = []

    for accuracy, attributes in sorted(performance.items(), key=lambda item: int(item[0])):
        pp = attributes.get("pp")

        if pp is not None:
            pp_lines.append(f"**{accuracy}%:** {pp:.2f} PP")

    pp_text = "\n".join(pp_lines) if pp_lines else "PP data unavailable"

    embed = discord.Embed(
        description=(
            f"**{beatmapset.get('artist')} - "
            f"{beatmapset.get('title')}**\n\n"
            f"[Maplink](https://osu.ppy.sh/beatmapsets/{beatmapset_id})\n"
            f"**Difficulty:** {data.get('version')}\n"
            f"**Stars:** {diff_attributes.get('star_rating')}★\n"
            f"**Mods:** {mods.upper()}\n"
            f"**Gamemode:** {mode}\n"
            f"**BPM:** {diff_attributes.get("bpm")}\n\n"

            f"**Calculated PP**\n{pp_text}"
        ),
        color=EMBED_COLOR
    )

    embed.add_field(
        name="Difficulty attributes",
        value=(
            f"**AR:** {diff_attributes.get('ar')} ▸ "
            f"**OD:** {diff_attributes.get('od')} ▸ "
            f"**HP:** {diff_attributes.get('hp')} ▸ "
            f"**CS:** {diff_attributes.get('cs')} ▸ "
            f"**Max Combo: {diff_attributes.get("max_combo")}x**"
        ),
        inline=False
    )

    embed.set_image(
        url=f"https://assets.ppy.sh/beatmaps/{beatmapset_id}/covers/cover.jpg"
    )

    embed.set_footer(text=f"Beatmap ID: {beatmap_id} | Beatmapset ID: {beatmapset_id}")

    return embed


def build_embed_for_all_mods(data: dict, result: dict, mode: str) -> list[discord.Embed]:
    beatmap_id = data["id"]
    beatmapset_id = data["beatmapset_id"]

    beatmapset = data.get("beatmapset")

    stars = data.get("difficulty_rating") or 0

    mods_data = result.get("mods", {})

    sorted_mods = sorted(
        mods_data.items(),
        key=lambda item: item[1].get("pp"),
        reverse=True
    )

    mods_per_page = 5
    embeds = []

    pages = [
        sorted_mods[i:i + mods_per_page]
        for i in range(0, len(sorted_mods), mods_per_page)
    ]

    for page_number, page_mods in enumerate(pages, start=1):
        embed = discord.Embed(
            title="PP Calculation for all mods",
            description=(
                f"**{beatmapset.get('artist')} - "
                f"{beatmapset.get('title')}**\n\n"
                f"**Difficulty:** {data.get('version')}\n"
                f"**Stars:** {stars:.2f}★\n"
                f"**Mode:** {mode}\n\n"
                f"**PP for all mods(100% accuracy)**\n\n"
            ),
            color = EMBED_COLOR
        )


        for mods, attributes in page_mods:
            pp = attributes.get("pp")
            mod_stars = attributes.get("stars")

            embed.add_field(
                name=f"{mods}",
                value= (
                    f"**{pp:.2f} PP**\n"
                    f"{mod_stars:.2f}★"
                    f""
                    ),
                    inline=False
            )

        embed.set_image(
            url=f"https://assets.ppy.sh/beatmaps/{beatmapset_id}/covers/cover.jpg"
        )

        embed.set_footer(text=f"Beatmap ID: {beatmap_id} | Page {page_number}/{len(pages)}")

        embeds.append(embed)

    return embeds