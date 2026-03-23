import discord
from discord.ext import commands
import openai
import os

# Configuration de base
intents = discord.Intents.default()
intents.message_content = True
intents.members = True # Nécessaire pour gérer le serveur (kick/ban)

bot = commands.Bot(command_prefix="!", intents=intents)

# Récupération des clés API (via les variables d'environnement de Render)
TOKEN = os.getenv("DISCORD_TOKEN")
openai.api_key = os.getenv("OPENAI_API_KEY")

@bot.event
async def on_ready():
    print(f'Connecté en tant que {bot.user}')

# 1. FONCTION IA (Réponses courtes)
@bot.command()
async def chat(ctx, *, question):
    """Discute avec l'IA."""
    async with ctx.typing():
        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Tu es un assistant Discord utile et drôle. Tes réponses doivent être très courtes, pas plus de 2 ou 3 phrases."},
                    {"role": "user", "content": question}
                ]
            )
            await ctx.send(response.choices[0].message.content)
        except Exception as e:
            await ctx.send(f"Erreur IA : {e}")

# 2. FONCTION IMAGE
@bot.command()
async def image(ctx, *, description):
    """Génère une image."""
    async with ctx.typing():
        try:
            response = openai.images.generate(
                prompt=description,
                n=1,
                size="512x512"
            )
            image_url = response.data[0].url
            await ctx.send(image_url)
        except Exception as e:
            await ctx.send(f"Erreur Image : {e}")

# 3. FONCTION GESTION DE SERVEUR (Ex: Supprimer des messages)
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    """Supprime un nombre précis de messages."""
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"{amount} messages supprimés !", delete_after=3)

# 4. FONCTION ANALYSE DE CODE ET BUGS
@bot.command()
@commands.is_owner() # Seulement toi peux utiliser ça
async def debug(ctx, *, bug_description):
    """Le bot lit son propre code et t'aide à le corriger."""
    async with ctx.typing():
        try:
            # Le bot lit son propre fichier
            with open("main.py", "r", encoding="utf-8") as file:
                code = file.read()
            
            prompt = f"Voici mon code source Python:\n\n{code}\n\nL'utilisateur a signalé ce bug/problème : '{bug_description}'. Dis-moi exactement quelle ligne changer et donne-moi le code corrigé de manière concise."
            
            response = openai.chat.completions.create(
                model="gpt-4", # Mieux pour le code
                messages=[{"role": "user", "content": prompt}]
            )
            
            # Si la réponse est trop longue pour Discord (limite 2000 caractères), on la coupe
            reponse_texte = response.choices[0].message.content
            if len(reponse_texte) > 2000:
                await ctx.send(reponse_texte[:1990] + "...")
            else:
                await ctx.send(reponse_texte)
        except Exception as e:
            await ctx.send(f"Erreur lors de l'analyse : {e}")

bot.run(TOKEN)
