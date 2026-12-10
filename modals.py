import discord

class StartModal(discord.ui.Modal, title="start modal"):
    sample_text = discord.ui.TextDisplay(
        "Sample text lorem ipsum"
    )