import discord


class AllModsView(discord.ui.View):
    def __init__(self, embeds: list[discord.Embed], author_id: int):
        super().__init__(timeout=60)

        self.embeds = embeds
        self.current_page = 0
        self.author_id = author_id
        self.message = None
        self.update_buttons()

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "You cannot use these buttons. They belong to the command author.",
                ephemeral=True
            )
            return False

        return True

    def update_buttons(self):
        self.previous_button.disabled = self.current_page == 0
        self.next_button.disabled = self.current_page >= len(self.embeds) - 1

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if self.message:
            await self.message.edit(view=self)

    @discord.ui.button(label="Previous", style=discord.ButtonStyle.secondary)
    async def previous_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        self.current_page -= 1
        self.update_buttons()

        await interaction.response.edit_message(
            embed=self.embeds[self.current_page],
            view=self
        )

    @discord.ui.button(label="Next", style=discord.ButtonStyle.secondary)
    async def next_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        self.current_page += 1
        self.update_buttons()

        await interaction.response.edit_message(
            embed=self.embeds[self.current_page],
            view=self
        )


class ModeSelect(discord.ui.View):
    def __init__(self, repository, guild_id: int, current_modes: list[str]):
        super().__init__(timeout=180)

        self.repository = repository
        self.guild_id = guild_id

        options = [
            discord.SelectOption(
                label="Osu!Standart",
                value="osu",
                default="osu" in current_modes
            ),
            discord.SelectOption(
                label="Osu!Taiko",
                value="taiko",
                default="taiko" in current_modes
            ),
            discord.SelectOption(
                label="Osu!catch",
                value="fruits",
                default="fruits" in current_modes
            ),
            discord.SelectOption(
                label="Osu!Mania",
                value="mania",
                default="mania" in current_modes
            ),
        ]

        self.select = discord.ui.Select(
            placeholder="Select gamemodes",
            min_values=1,
            max_values=4,
            options=options
        )

        self.select.callback = self.select_modes
        self.add_item(self.select)

    async def select_modes(self, interaction: discord.interactions):
        await self.repository.set_enabled_modes(
            self.guild_id,
            modes=self.select.values
        )

        await interaction.response.edit_message(
            content=f"Enabled gamemodes: {', '.join(self.select.values)}",
            view=None
        )