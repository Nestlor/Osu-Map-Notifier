import logging
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands
import httpx
from components.parsers.hinaiClient import HinaiClient
from components.osu.utils import extract_beatmap_id, extract_beatmapset_id, get_mode
from discord_bot.utils import AllModsView, ModeSelect

from .embeds import build_beatmapset_embed, build_embed_for_all_mods, build_pp_beatmapset_embed

MAX_LIMIT = 15

hinai_client = HinaiClient()


def register_commands(bot: commands.Bot, osu_client, monitor) -> None:

# beatmapset info/testing

    @bot.hybrid_command(name="beatmap", description="Get information about beatmapset")
    @app_commands.describe(beatmapset_id="id карты")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def beatmap(ctx: commands.Context, beatmapset_id: Optional[int] = None):
        await ctx.defer()
        
        try:
            if beatmapset_id is None:
                if ctx.message.reference is None:
                    await ctx.send("Enter the Beatmap ID or reply to the message with an osu link")
                    return

                reference = ctx.message.reference

                if reference.resolved is None:
                    reference_message = await ctx.channel.fetch_message(
                        reference.message_id
                    )
                else:
                    reference_message = reference.resolved

                beatmapset_id = extract_beatmapset_id(
                    reference_message.content
                )
                logging.info("Extracted Beatmap ID for find use: %s", beatmapset_id)

                if beatmapset_id is None:
                    await ctx.send("Unable to find Beatmap")
                    return
                
            data = await osu_client.get_beatmapsets(beatmapset_id)

            await ctx.reply(embed=build_beatmapset_embed(data), mention_author=False)            

        except Exception:
            logging.exception("beatmapset command error")
            await ctx.reply(
                "Unable to retrieve the beatmapset",
                mention_author=False
            )

    @bot.hybrid_command(name="check", description="Тестовая проверка последних карт")
    @app_commands.describe(limit="Сколько сетов отправить (1-15)")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def check(ctx: commands.Context, limit: int = 10):
        limit = max(1, min(limit, 15))

        await ctx.defer(ephemeral=True)

        try:
            await ctx.send(f"Проверяю карты. Лимит: {limit}")

            sent = await monitor.check_beatmapsets(guild_id=ctx.guild.id, limit=limit)

            await ctx.send(f"The check is complete. Sets sent: {sent}")
            
        except Exception:
            logging.exception("Manual Verification Error")
            await ctx.send("An error occurred during the verification.")


# settings for notifications
    
    @bot.hybrid_command(name="setchannel", description="set notification channel")
    @app_commands.describe(channel="Notification Channel")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def set_channel(ctx: commands.Context, channel: discord.TextChannel):
        try:
            await monitor.repository.set_channel(ctx.guild.id, channel.id)
            await ctx.reply(f"The notification channel has been set up: {channel.mention}", ephemeral=True)

        except Exception:
            logging.exception("Error specifying the channel")
            await ctx.reply("Unable to save the channel", ephemeral=True)

    @bot.hybrid_command(name="setgamemode", description="set gamemodes for new mapset notifications")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def set_modes(ctx: commands.Context):
        await ctx.defer()

        try:
            current_modes = await monitor.repository.get_enabled_modes(ctx.guild.id)

            view = ModeSelect(monitor.repository, 
                              ctx.guild.id, 
                              current_modes
                              )

            await ctx.reply(
                "Select gamemodes for notifications:",
                view=view
            )

        except Exception:
            logging.exception("Failed to configure gamemodes")
            await ctx.reply("An error occured while configuring gamemodes")

#  PP commands

    @bot.hybrid_command(name="get-pp", description="get pp calculation for certain accuracy and mods")
    @app_commands.describe(beatmapset_id="beatmapset id", mode="Gamemode(Example: Osu, Mania, Catch etc.)", mods="Mods(Example: HDDT, DTHR, NM)")
    @commands.guild_only()
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def get_attr_pp(ctx: commands.Context, beatmapset_id: Optional[int] = None, mods: Optional[str] = "nm", mode: Optional[str] = "osu",):
        await ctx.defer()
        try:
            if beatmapset_id is None:
                if ctx.message.reference is None:
                    await ctx.send(
                        "Enter the Beatmap ID or reply to the message with an osu! link."
                    )
                    return

                reference = ctx.message.reference

                if reference.resolved is None:
                    referenced_message = await ctx.channel.fetch_message(
                        reference.message_id
                    )
                else:
                    referenced_message = reference.resolved


                beatmapset_id = extract_beatmap_id(
                    referenced_message.content
                )
                logging.info("Extracted Beatmap ID for attr use: %s", beatmapset_id)

                if beatmapset_id is None:
                    await ctx.send("Unable to find Beatmapset ID")
                    return


            data = await osu_client.get_beatmap(beatmapset_id)

            mode = get_mode(data)

            result = await hinai_client.get_attributed_pp(
                beatmap_id=beatmapset_id,
                mods=mods,
                mode=mode
            )

            embed = build_pp_beatmapset_embed(data, result, mods, mode=mode)

            await ctx.send(embed=embed)

        # except httpx.HTTPStatusError as e:
        #     await ctx.send(f"Hinamizawa API error: HTTP {e.response.status_code}")

        except Exception:
            logging.exception("get_attr_pp command error")
            await ctx.reply(
                f"Unable to retrieve the information",
                mention_author=False
            )

    @bot.hybrid_command(name="get-all-pp", description="get calculation for all mods available")
    @app_commands.describe(beatmapset_id="beatmap_id")
    @commands.guild_only()
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def get_all_pp(ctx: commands.Context, beatmapset_id: Optional[int] = None, mode: str = "osu"):
        await ctx.defer()

        try:
            if beatmapset_id is None:
                if ctx.message.reference is None:
                    await ctx.send("Enter the Beatmap ID or reply to the message with an osu! link.")
                    return
                reference = ctx.message.reference

                if reference.resolved is None:
                    referenced_message = await ctx.channel.fetch_message(reference.message_id)

                else:
                    referenced_message = reference.resolved

                beatmapset_id = extract_beatmap_id(
                    referenced_message.content
                )
                logging.info("Extracted Beatmap ID for all mods use: %s", beatmapset_id)

                if beatmapset_id is None:
                    await ctx.send("Unable to find Beatmapset Id")
                    return

            data = await osu_client.get_beatmap(beatmapset_id)

            mode = get_mode(data)

            result = await hinai_client.get_pp_allMods(beatmap_id=beatmapset_id, mode=mode)

            embeds = build_embed_for_all_mods(data, result, mode=mode)

            if not embeds:
                await ctx.send("No PP data available for this beatmap.")
                return

            print(f"Total embeds: {len(embeds)}")

            view = AllModsView(embeds, author_id=ctx.author.id)

            await ctx.send(
                embed=embeds[0],
                view=view
            )

        except httpx.HTTPStatusError as e :
            await ctx.send(f"Hinamizawa API error: HTTP {e.response.status_code}")

        except Exception:
            logging.exception("get-all-pp command error")
            await ctx.reply(
                f"Unable to retrieve the information",
                mention_author=False
            )