
from datetime import datetime
import json
import os
import asyncio
import discord
from discord.ext import commands
import requests


def convertir_a_prompt(mensajes):

    texto = ""

    for m in mensajes:

        rol = m["role"]

        contenido = m["content"]

        if rol == "system":
            texto += f"Instrucciones: {contenido}\n\n"

        elif rol == "user":
            texto += f"Usuario: {contenido}\n"

        elif rol == "assistant":
            texto += f"Asistente: {contenido}\n"

    texto += "\nAsistente:"

    return texto



# ---------- OLLAMA ----------
def preguntar_ollama(pregunta):

    url = "http://localhost:11434/api/generate"

    datos = {
        "model": "llama3:latest",
        "prompt": "Responde solo en español, claro y natural:\n" + pregunta,
        "stream": False,
        "num_predict": 120,
        "temperature": 0.4
    }

    try:
        respuesta = requests.post(url, json=datos, timeout=90)

        data = respuesta.json()

        print("OLLAMA:", data)  # debug

        texto = data.get("response", "").strip()

        if texto:
            return texto

        return "🤖 No obtuve respuesta clara, intenta reformular tu pregunta."

    except Exception as e:

        print("ERROR OLLAMA:", e)

        return "❌ Me e tardado demasiado, disculpame, no le comentes a AwuitaDeUva de esto."



# ---------- CONFIG ----------

my_id = 1185735752462643260

cache_respuestas = {}


frases_buenas = [
    "awuita es el mejor",
    "awuita es crack",
    "awuita es pro",
    "awuita es genial",
    "amo a awuita",
    "awuita es god",
    "clismar es el mejor",
    "clismar es crack"
]

frases_malas = [
    "awuita es malo",
    "awuita apesta",
    "odio a awuita",
    "awuita es tonto",
    "awuita es feo",
    "awuita es basura"
]

ARCHIVO_MEMORIA = "memoria.json"


notas = {}

permisos = {
    my_id:["limpiar", "notas"]
}


intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

#------funciones-----

def detectar_intencion(texto):

    texto = texto.lower().strip()

    # SALUDOS PRIMERO
    if texto in [
        "hola", "holaa", "hey", "buenas",
        "buenos dias", "buenas tardes", "buenas noches"
    ]:
        return "saludo"

    if any(x in texto for x in ["tarea", "explica", "que es", "define"]):
        return "estudio"

    if any(x in texto for x in ["jaja", "xd", "lol", "broma",]):
        return "casual"

    if any(x in texto for x in ["ayuda", "help", "problema"]):
        return "ayuda"

    return "normal"


def marcar_presentado(user_id):

    user_id = str(user_id)

    presentados[user_id] = True

    with open(ARCHIVO_PRESENTADOS, "w", encoding="utf-8") as f:
        json.dump(presentados, f, indent=4)


def tiene_permiso(user_id, comando):
    if user_id == my_id:
        return True  # El creador siempre tiene permiso

    return comando in permisos.get(user_id, [])



#-----memoria-----

# Cargar o crear memoria
if os.path.exists(ARCHIVO_MEMORIA):
    with open(ARCHIVO_MEMORIA, "r", encoding="utf-8") as f:
        memoria = json.load(f)
else:
    memoria = {}
    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(memoria, f, ensure_ascii=False, indent=4)


def guardar_memoria(user_id, role, texto):       #------Guardar memoria----

    user_id = str(user_id)  # Convertir a texto

    if user_id not in memoria:
        memoria[user_id] = []

    memoria[user_id].append({
        "role": role,
        "content": texto
    })

    # Máx 15 mensajes por usuario
    memoria[user_id] = memoria[user_id][-8:]

    # Guardar en archivo
    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump(memoria, f, ensure_ascii=False, indent=4)


ARCHIVO_PRESENTADOS = "presentados.json"                 #----presentados----

# Cargar presentados
if os.path.exists(ARCHIVO_PRESENTADOS):
    with open(ARCHIVO_PRESENTADOS, "r", encoding="utf-8") as f:
        presentados = json.load(f)
else:
    presentados = {}
    with open(ARCHIVO_PRESENTADOS, "w", encoding="utf-8") as f:
        json.dump(presentados, f, indent=4)




#----mi config creator for bot-----

def solo_creador():
    async def predicate(ctx):
        return ctx.author.id == my_id
    return commands.check(predicate);


async def permiso_error(ctx, error):
    if isinstance(error, commands.CheckFailure):
        await ctx.send("❌ Este comando es de Awuita")



# ---------- EVENTOS ----------
@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Game("Asistente de Clismar 🤖")
    )
    print(f"Bot conectado como {bot.user}")


@bot.event
async def on_member_join(member):                #--------------Bienvenidos---------------------------------------

    embed = discord.Embed(
        title="🎉 Bienvenido",
        description="Gracias por unirte al servidor de AwuitaDeUva 🍇",
        color=discord.Color.purple()
    )

    embed.set_thumbnail(url=member.avatar.url)

    try:
        await member.send(embed=embed)
    except:
        pass


@bot.event
async def on_message(message):

    if message.author == bot.user:
        return


    # ===============================
    # COMANDOS EN DM (SOLO TÚ)
    # ===============================
    if message.guild is None:

        if message.author.id == my_id:

            if message.content.startswith(bot.command_prefix):
                await bot.process_commands(message)
                return


    # ===============================
    # COMANDOS NORMALES
    # ===============================
    if message.content.startswith(bot.command_prefix):
        await bot.process_commands(message)
        return


    user_id = message.author.id
    user_str = str(user_id)


    # ===============================
    # FRASES
    # ===============================
    frases_creador = [
        "quien te creo",
        "quien te creó",
        "quien hizo el bot",
        "quien te programo",
        "quien te programó",
        "quien es tu creador",
        "quien es tu dueño",
        "quien te hizo"
    ]

    frases_saludo = [
        "hola", "holaa", "hey", "buenas",
        "buenos dias", "buenas tardes", "buenas noches"
    ]

    frases_nombre = [
        "como te llamas", "cuál es tu nombre", "cual es tu nombre",
        "como te llamas?", "quien eres", "quién eres",
        "como te dicen", "como te dicen?"
    ]

    frases_hora = [
        "que hora es", "qué hora es", "dime la hora", "hora actual",
        "qué horas son", "que horas son", "me dices la hora", "hora por favor"
    ]


    # ===============================
    # MENSAJES PRIVADOS (DM)
    # ===============================
    if message.guild is None:

        if user_id != my_id:
            return


        texto = message.content.lower().strip()

        guardar_memoria(user_id, "user", texto)


        if any(frase in texto for frase in frases_creador):

            creador = await bot.fetch_user(my_id)

            await message.channel.send(
                f"👑 Tú eres mi creador {creador.mention} 💜🔥"
            )
            return


        sistema = (
            "Eres MOMO, asistente personal de Awuita. "
            "Reconoces que él es tu creador. "
            "SIEMPRE respondes en español."
        )


        mensajes = [{"role": "system", "content": sistema}]
        mensajes += memoria.get(user_str, [])


        msg = await message.channel.send("⏳ Pensando...")


        if user_str not in cache_respuestas:
            cache_respuestas[user_str] = {}


        if texto in cache_respuestas[user_str]:

            print("⚡ CACHE DM")
            respuesta = cache_respuestas[user_str][texto]

        else:

            print("🤖 IA DM")

            respuesta = await asyncio.to_thread(
                preguntar_ollama,
                convertir_a_prompt(mensajes)
            )

            cache_respuestas[user_str][texto] = respuesta


        guardar_memoria(user_id, "assistant", respuesta)

        await msg.edit(content=respuesta)

        return


    # ===============================
    # MENSAJES EN SERVIDOR (CON @)
    # ===============================
    if bot.user.mentioned_in(message):


        # Limpiar mención correctamente
        pregunta = message.content

        # Quitar <@ID> y <@!ID>
        pregunta = pregunta.replace(f"<@{bot.user.id}>", "")
        pregunta = pregunta.replace(f"<@!{bot.user.id}>", "")

        pregunta = pregunta.strip().lower()


        # ===============================
        # SALUDO PRIORIDAD
        # ===============================
        ya_presentado = presentados.get(user_str, False)

        es_saludo = any(
            saludo in pregunta
            for saludo in frases_saludo
        )


        if es_saludo and not ya_presentado:

            print("🛑 SALUDO DETECTADO - SIN IA")

            await message.channel.send(
                "👋 ¡Hola! Soy **MOMO**, tu asistente 🤖\n"
                "¿En qué puedo ayudarte hoy?"
            )

            marcar_presentado(user_id)
            return


        guardar_memoria(user_id, "user", pregunta)


        # ===============================
        # RESPUESTAS DIRECTAS
        # ===============================
        if any(frase in pregunta for frase in frases_creador):

            creador = await bot.fetch_user(my_id)

            await message.channel.send(
                f"👑 Mi creador es {creador.mention} 💜🔥"
            )
            return


        if any(frase in pregunta for frase in frases_nombre):

            await message.channel.send(
                "🤖 Me llamo **MOMO**, asistente personal de **Clismar** 💜🔥"
            )
            return


        if any(frase in pregunta for frase in frases_hora):

            hora = datetime.now().strftime("%H:%M:%S")

            await message.channel.send(
                f"⏰ La hora actual es: **{hora}**"
            )
            return


        # ===============================
        # SISTEMA
        # ===============================
        if not ya_presentado:

            sistema = (
                "Eres MOMO, asistente del servidor. "
                "Preséntate solo una vez. "
                "SIEMPRE en español."
            )

        else:

            sistema = (
                "Eres MOMO, asistente del servidor. "
                "Responde normal. "
                "No te presentes."
            )


        # ===============================
        # INTENCIÓN
        # ===============================
        intencion = detectar_intencion(pregunta)

        print("INTENCIÓN:", intencion)
        # Bloquear saludo por intención
        if intencion == "saludo":

            print("🛑 SALUDO POR INTENCIÓN - BLOQUEADO")

            if True:   #not presentados.get(user_str, False):

                await message.channel.send(
                    "👋 ¡Hola! Soy **MOMO**, tu asistente 🤖\n"
                    "¿En qué puedo ayudarte hoy?"
                )

                marcar_presentado(user_id)

            return



        # ===============================
        # IA + CACHE
        # ===============================
        mensajes = [
            {
                "role": "system",
                "content": sistema + f" Intención: {intencion}"
            }
        ]

        mensajes += memoria.get(user_str, [])


        msg = await message.channel.send("⏳ Pensando...")


        if user_str not in cache_respuestas:
            cache_respuestas[user_str] = {}


        if pregunta in cache_respuestas[user_str]:

            print("⚡ CACHE SERVER")
            respuesta = cache_respuestas[user_str][pregunta]

        else:

            print("🤖 IA SERVER")

            respuesta = await asyncio.to_thread(
                preguntar_ollama,
                convertir_a_prompt(mensajes)
            )

            cache_respuestas[user_str][pregunta] = respuesta


        guardar_memoria(user_id, "assistant", respuesta)

        await msg.edit(content=respuesta)


        if not ya_presentado:
            marcar_presentado(user_id)


        return


    await bot.process_commands(message)


# ---------- COMANDOS ----------

@bot.command()
async def vercache(ctx):

    if ctx.author.id != my_id:
        await ctx.send("❌ Este comando es solo para Awuita")
        return


    if not cache_respuestas:
        await ctx.send("📦 Cache vacío")
        return


    texto = ""

    for i, (k, v) in enumerate(cache_respuestas.items(), start=1):

        texto += f"{i}. ❓ {k}\n"


    if len(texto) > 1900:
        await ctx.send("📦 Cache muy grande, revisa consola")
    else:
        await ctx.send(f"```{texto}```")




@bot.command()
async def vercacheuser(ctx, user: discord.User):

    # Solo tú puedes usarlo
    if ctx.author.id != my_id:
        await ctx.send("❌ No tienes permitido usar este comando")      #------se usa = !vercacheuser @user
        return


    uid = str(user.id)


    if uid not in cache_respuestas or not cache_respuestas[uid]:

        await ctx.send(f"📦 {user.name} no tiene cache")
        return


    texto = f"📦 Cache de {user.name}:\n\n"


    for i, pregunta in enumerate(cache_respuestas[uid].keys(), start=1):

        texto += f"{i}. ❓ {pregunta}\n"


    if len(texto) > 1900:
        await ctx.send("📦 Cache muy grande, revisa consola")
    else:
        await ctx.send(f"```{texto}```")



@bot.command()
async def clearcache(ctx):

    if ctx.author.id != my_id:
        return

    cache_respuestas.clear()

    await ctx.send("🧹 Cache limpiado")



@bot.command()
async def borrarmemoria(ctx):    #-----borrar memoria------

    if ctx.author.id != my_id:
        await ctx.send("❌ Solo AwuitaDeUva puede borrar mi memoria")
        return

    memoria.clear()

    with open(ARCHIVO_MEMORIA, "w", encoding="utf-8") as f:
        json.dump({}, f, indent=4)

    await ctx.send("🗑️ Memoria borrada")    #--se usa como= !borrarmemoria



@bot.command()
async def quitarpermiso(ctx, usuario: discord.Member, comando):

    if ctx.author.id != my_id:
        await ctx.send("❌ Solo Awuita puede quitar permisos")    #quitar permisos
        return

    if usuario.id in permisos and comando in permisos[usuario.id]:
        permisos[usuario.id].remove(comando)

    await ctx.send(f"🚫 {usuario.mention} ya NO puede usar {comando}")


@bot.command()
async def darpermiso(ctx, usuario: discord.Member, comando):   #dar permisos

    if ctx.author.id != my_id:
        await ctx.send("❌ Solo Awuita puede dar permisos")
        return

    permisos.setdefault(usuario.id, [])

    if comando not in permisos[usuario.id]:
        permisos[usuario.id].append(comando)

    await ctx.send(f"✅ {usuario.mention} ahora puede usar {comando}")


@bot.command()
async def dm(ctx, usuario: discord.Member, *, mensaje):

    try:
        await usuario.send(f"📩 Mensaje de {ctx.author.name}: {mensaje}")    #mensajes privado
        await ctx.send("Mensaje enviado correctamente ✅")
    except:
        await ctx.send("No pude enviar el mensaje ❌")
 # se usa = !dm @Usuario Hola como estas

@bot.command()
async def hola(ctx):
    await ctx.send("Hola 👋 soy tu bot")


@bot.command()
async def info(ctx):
    embed = discord.Embed(
        title="Bot de AwuitaDeUva",
        description="Soy un bot en desarrollo 🤖",
        color=discord.Color.blue()
    )

    embed.add_field(name="Versión", value="1.0", inline=False)   #info
    embed.set_footer(text="Bot creado con Python")

    await ctx.send(embed=embed)


@bot.command()
async def limpiar(ctx, cantidad: int):

    if not tiene_permiso(ctx.author.id, "limpiar"):
        await ctx.send("❌ No tienes permitido usar este comando")
        return

    await ctx.channel.purge(limit=cantidad)


@bot.command()
async def nota(ctx, *, texto):

    if not tiene_permiso(ctx.author.id, "nota"):
        await ctx.send("❌ Este comando es de AwuitaDeUva")
        return

    user_id = ctx.author.id

    if user_id not in notas:
        notas[user_id] = []

    notas[user_id].append(texto)

    await ctx.send("📝 Nota guardada")




@bot.command()
async def notas(ctx):

    if not tiene_permiso(ctx.author.id, "nota"):
        await ctx.send("❌ Este comando es de AwuitaDeUva")
        return
    
    user_id = ctx.author.id

    if user_id not in notas or not notas[user_id]:
        await ctx.send("No tienes notas")
        return

    lista = "\n".join(notas[user_id])
    await ctx.send(lista)
    

#-----Errores------


@bot.command()
async def secreto(ctx):

    if ctx.author.id != my_id:
        await ctx.send("❌ Este comando es solo para Awuita")
        return

    await ctx.send("🔐 Acceso permitido")


# ---------- RUN ----------
bot.run(os.getenv("TOKEN"))