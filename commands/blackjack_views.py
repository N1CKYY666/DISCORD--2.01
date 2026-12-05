
import asyncio

import discord


class BlackjackView(discord.ui.View):
    """Restrict controls to the player and settle exactly once."""

    def __init__(self, author, game, wager, settle, make_embed):
        super().__init__(timeout=60)
        self.author = author
        self.game = game
        self.wager = wager
        self.settle = settle
        self.make_embed = make_embed
        self.message = None
        self.lock = asyncio.Lock()
        self.finished = False

    def embed(self):
        game = self.game
        ended = game.result is not None
        dealer = game.display(game.dealer if ended else game.dealer[:1])
        if not ended:
            dealer += '  [?]'
        description = (
            f'{self.author.mention}\n\n'
            f'☾ **Wager:** {self.wager:,} Livres\n'
            '☾ **Entry fee:** 50 Livres\n\n'
            f'**Olrox:** {dealer}\n\n'
            f'**Your hand:** {game.display(game.player)}\n'
            f'**Total:** {game.score(game.player)}\n\n'
        )
        if ended:
            labels = {'win': 'Victory', 'natural': 'Blackjack',
                      'push': 'Push', 'loss': 'Defeat'}
            units = self.wager // 1000
            prizes = {'win': f'{2 * units} Louis d\'or',
                      'natural': f'{5 * units // 2} Louis d\'or',
                      'push': f'{self.wager:,} Livres returned',
                      'loss': 'None'}
            description += (
                f'**Result:** {labels[game.result]}\n'
                f'**Payout:** {prizes[game.result]}'
            )
        else:
            description += '*Your move. Hit or stand?*'
        return self.make_embed('BLACKJACK', description)

    async def interaction_check(self, interaction):
        if interaction.user.id == self.author.id:
            return True
        await interaction.response.send_message(
            'This is not your hand.', ephemeral=True
        )
        return False

    def finish(self):
        if not self.finished:
            self.settle(self.game.result)
            self.finished = True
            for child in self.children:
                child.disabled = True
            self.stop()

    async def play(self, interaction, hit):
        async with self.lock:
            if self.finished:
                await interaction.response.send_message(
                    'This hand is closed.', ephemeral=True
                )
                return
            if hit:
                self.game.hit()
            else:
                self.game.stand()
            if self.game.result is not None:
                self.finish()
            await interaction.response.edit_message(
                embed=self.embed(), view=self
            )

    @discord.ui.button(label='Hit', style=discord.ButtonStyle.success)
    async def hit(self, interaction, button):
        await self.play(interaction, True)

    @discord.ui.button(label='Stand', style=discord.ButtonStyle.secondary)
    async def stand(self, interaction, button):
        await self.play(interaction, False)

    async def on_timeout(self):
        async with self.lock:
            if self.finished:
                return
            self.game.stand()
            self.finish()
            if self.message:
                try:
                    await self.message.edit(embed=self.embed(), view=self)
                except discord.HTTPException:
                    pass
