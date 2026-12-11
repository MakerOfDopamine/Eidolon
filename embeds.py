import discord

class BasicMessage(discord.Embed):
    def __init__(self, title: str = "Placeholder text", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.purple())
        self.title = title
        self.description = description

class

class Camp(discord.Embed):
    def __init__(self, title: str = "Placeholder text", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.orange())
        # TODO