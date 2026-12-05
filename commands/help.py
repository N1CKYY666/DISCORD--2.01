"""Interactive command archive for The Real Olrox."""

from pathlib import Path

import discord
from discord.ext import commands

GIF_DIR = Path(__file__).resolve().parent.parent / 'assets' / 'gifs'
CATEGORIES = {
    'General': ('hello', 'heh', 'fact', 'history'),
    'Weather & Audio': ('weather', 'night', 'say'),
    'Interactive': ('checking', 'english'),
    'Experience': ('rank', 'leaderboard'),
    'Economy & Jobs': ('balance', 'daily', 'jobs', 'job', 'work'),
    'Missions': ('mission',),
    'Emporium': ('shop', 'buy', 'inventory', 'gift'),
    'Marriage & Social': ('propose', 'marriage', 'divorce', 'profile',
                          'server'),
    'Casino': ('coinflip', 'dice', 'blackjack'),
}
DESCRIPTIONS = {
    'fact': 'Discover a random fact.',
    'history': 'Explore a historical fact or event.',
    'weather': 'Check the current weather in a city.',
    'night': 'Check moon phase, sunrise and sunset times for a city.',
    'say': 'Convert your text into spoken audio.',
    'checking': 'Check whether an image shows a restricted area.',
    'english': 'Practice English with audio challenges across four levels.',
    'propose': 'Send a marriage proposal to another member.',
    'marriage': 'View your marriage or another member’s marriage.',
    'divorce': 'End your current marriage.',
}
EXAMPLES = {
    'work': '$work random',
    'coinflip': '$coinflip 100 heads',
    'dice': '$dice 100 6',
    'blackjack': '$blackjack 1000',
}


class HelpView(discord.ui.View):
    """Let the requesting member browse available commands."""

    def __init__(self, bot, author_id):
        super().__init__(timeout=180)
        self.bot = bot
        self.author_id = author_id
        self.message = None
        self.category = 'Home'
        options = [discord.SelectOption(label='Home', emoji='🌙')]
        options.extend(discord.SelectOption(label=name)
                       for name in CATEGORIES)
        self.menu = discord.ui.Select(
            placeholder='Choose a chapter...', options=options
        )
        self.menu.callback = self.choose
        self.add_item(self.menu)

    def embed(self):
        if self.category == 'Home':
            description = (
                '*Lost already? How predictable.*\n\n'
                'Welcome to my command archive. Select a chapter below '
                'to explore the commands available to you.\n\n'
                + '\n'.join(f'☾ **{name}**' for name in CATEGORIES)
                + '\n\n**Prefix:** `$`\n'
                '`<argument>` required · `[argument]` optional'
            )
        else:
            blocks = []
            for name in CATEGORIES[self.category]:
                command = self.bot.get_command(name)
                if command is None or command.hidden:
                    continue
                usage = f'${command.qualified_name} {command.signature}'
                block = f'☾ **`{usage.strip()}`**\n'
                block += (
                    command.short_doc or DESCRIPTIONS.get(
                        name, 'No description available.'
                    )
                )
                if name in EXAMPLES:
                    block += f'\n**Example:** `{EXAMPLES[name]}`'
                if command.aliases:
                    aliases = ', '.join(f'`${a}`' for a in command.aliases)
                    block += f'\n**Aliases:** {aliases}'
                blocks.append(block)
            description = (
                f'**✦ ── {self.category.upper()} ── ✦**\n\n'
                + ('\n\n'.join(blocks) or 'No commands available.')
            )
        embed = discord.Embed(
            title='✦ ───── COMMAND ARCHIVE ───── ✦',
            description=description,
            color=0x74459A,
        )
        if (GIF_DIR / 'still.gif').is_file():
            embed.set_thumbnail(url='attachment://still.gif')
        if (GIF_DIR / 'divider1.gif').is_file():
            embed.set_image(url='attachment://divider1.gif')
        embed.set_footer(text='THE REAL OLROX • Knowledge is power.')
        return embed

    async def interaction_check(self, interaction):
        if interaction.user.id == self.author_id:
            return True
        await interaction.response.send_message(
            'Open your own archive with `$help`.', ephemeral=True
        )
        return False

    async def choose(self, interaction):
        self.category = self.menu.values[0]
        for option in self.menu.options:
            option.default = option.label == self.category
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_timeout(self):
        self.menu.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class Help(commands.Cog):
    """Provide the interactive command archive."""

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='help')
    async def help_command(self, ctx):
        """Browse Olrox's command archive."""
        view = HelpView(self.bot, ctx.author.id)
        files = [
            discord.File(GIF_DIR / name, filename=name)
            for name in ('still.gif', 'divider1.gif')
            if (GIF_DIR / name).is_file()
        ]
        view.message = await ctx.send(
            embed=view.embed(), files=files, view=view
        )


async def setup(bot):
    """Replace the default Discord help command."""
    bot.help_command = None
    await bot.add_cog(Help(bot))
