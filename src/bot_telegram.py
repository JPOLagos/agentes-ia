import os
import sys
import sqlite3
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from valores import obtener_valores, convertir_moneda
from noticias import obtener_resumen_matutino_noticias
from nublense import obtener_proximo_partido_nublense, formatear_saludo_matutino_nublense
from busqueda import buscar_web
from despliegue import listar_proyectos_locales, desplegar_proyecto
import datetime
import pytz

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TOKEN:
    print("❌ ERROR: No se encontró TELEGRAM_TOKEN en el archivo .env", flush=True)

llm = ChatOllama(
    model="llama3.2",
    temperature=0.2,
    num_predict=150
)

historiales = {}

def init_db():
    conn = sqlite3.connect("/root/agentes-ia/notas.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            texto TEXT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

SYSTEM_PROMPT = """Eres un asistente de Inteligencia Artificial altamente preciso, conciso y profesional.
Tus reglas de comportamiento son:
1. Responde de forma clara, directa, breve y en español. Respuestas de máximo 2 a 3 oraciones.
2. Si no sabes la respuesta o no estás seguro de un hecho, admite francamente que no tienes la información.
3. Sé breve y útil, usando formateo con viñetas o negrita para facilitar la lectura en teléfonos móviles."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = (
        "🤖 *¡Hola! Soy tu Agente de IA Repotenciado.*\n\n"
        "Puedo ayudarte con seguimiento a Ñublense, búsquedas web, finanzas, tareas y despliegue de demos para clientes.\n\n"
        "📌 *Comandos disponibles:*\n"
        "• `/nublense` - Próximo partido y noticias de Ñublense\n"
        "• `/buscar <consulta>` - Búsqueda en tiempo real en la web\n"
        "• `/proyectos` - Ver repositorios/demos para clientes\n"
        "• `/desplegar <nombre>` - Levantar sitio web para cliente\n"
        "• `/noticias` - Titulares destacados del día\n"
        "• `/valores` - Dólar, UF, Euro y UTM en tiempo real\n"
        "• `/convertir <monto> <usd|uf|eur>` - Conversor de divisas\n"
        "• `/recordar <texto>` - Guardar una nota o recordatorio\n"
        "• `/notas` - Ver tus notas guardadas\n"
        "• `/borrarnotas` - Eliminar todas tus notas\n"
        "• Escríbeme cualquier pregunta para usar la IA."
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    texto = update.message.text
    print(f"📩 Mensaje recibido de {user_id}: {texto}", flush=True)

    # Detectar si la pregunta requiere información en vivo (clima, precios, eventos recientes)
    palabras_clave_busqueda = ["clima", "tiempo", "precio", "cuanto cuesta", "cuánto cuesta", "noticia", "partido", "chillan", "chillán"]
    necesita_busqueda = any(p in texto.lower() for p in palabras_clave_busqueda)

    if user_id not in historiales:
        historiales[user_id] = [SystemMessage(content=SYSTEM_PROMPT)]

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    if necesita_busqueda:
        print(f"🔍 Ejecutando búsqueda web automática para: {texto}", flush=True)
        info_web = buscar_web(texto)
        prompt_enriquecido = (
            f"El usuario pregunta: '{texto}'.\n"
            f"Información encontrada en la web en tiempo real:\n{info_web}\n\n"
            "Responde de forma concisa en 2 o 3 oraciones usando esa información."
        )
        historiales[user_id].append(HumanMessage(content=prompt_enriquecido))
    else:
        historiales[user_id].append(HumanMessage(content=texto))
    
    if len(historiales[user_id]) > 7:
        historiales[user_id] = [historiales[user_id][0]] + historiales[user_id][-6:]

    try:
        respuesta = await llm.ainvoke(historiales[user_id])
        historiales[user_id].append(AIMessage(content=respuesta.content))
        await update.message.reply_text(respuesta.content)
        print(f"📤 Respuesta enviada a {user_id}", flush=True)
    except Exception as e:
        print(f"❌ Error procesando mensaje con Ollama: {e}", flush=True)
        await update.message.reply_text("❌ Ocurrió un error al procesar tu mensaje. Asegúrate de que Ollama esté activo.")

async def nublense_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    p = obtener_proximo_partido_nublense()
    linea = formatear_saludo_matutino_nublense(p)
    
    mensaje = (
        f"🔴 *Información de Ñublense*\n\n"
        f"{linea}"
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def buscar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args)
    if not query:
        await update.message.reply_text("⚠️ Uso: `/buscar clima hoy en Chillan`", parse_mode="Markdown")
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    info = buscar_web(query)
    
    prompt = f"El usuario buscó: '{query}'. Resultados:\n{info}\nResponde en 2-3 oraciones breves."
    try:
        res = await llm.ainvoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)])
        await update.message.reply_text(f"🔍 *Resultados de Búsqueda Web:*\n\n{res.content}", parse_mode="Markdown")
    except Exception:
        await update.message.reply_text(f"🔍 *Resultados encontrados:*\n\n{info}", parse_mode="Markdown")

async def proyectos_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    proyectos = listar_proyectos_locales()
    if not proyectos:
        await update.message.reply_text("📁 No hay proyectos creados aún en `/root/demos`. Puedes desplegar uno nuevo con `/desplegar nombre_proyecto`.")
        return
        
    msg = "📂 *Proyectos Disponibles para Demos:*\n\n"
    for p in proyectos:
        msg += f"• `{p}`\n"
    msg += "\nUsa `/desplegar <nombre>` para generar el enlace de vista previa para un cliente."
    await update.message.reply_text(msg, parse_mode="Markdown")

async def desplegar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Uso: `/desplegar barberia-demo`", parse_mode="Markdown")
        return

    nombre = context.args[0]
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    res = desplegar_proyecto(nombre, puerto=8080)
    
    mensaje = (
        f"🚀 *¡Proyecto Desplegado con Éxito!*\n\n"
        f"📌 *Proyecto*: `{res['proyecto']}`\n"
        f"🌐 *URL de Demo*: {res['url']}\n\n"
        f"*(Puedes enviar este enlace a tu cliente para mostrarle el trabajo)*"
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def noticias_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    resumen_noticias = obtener_resumen_matutino_noticias()
    mensaje = f"📰 *Resumen de Noticias Destacadas*\n\n{resumen_noticias}"
    await update.message.reply_text(mensaje, parse_mode="Markdown", disable_web_page_preview=True)

async def valores_ahora(update: Update, context: ContextTypes.DEFAULT_TYPE):
    v = obtener_valores()
    mensaje = (
        f"📊 *Indicadores Económicos de Chile*\n\n"
        f"💵 *Dólar*: ${v['dolar']:,.2f} CLP\n"
        f"📈 *UF*: ${v['uf']:,.2f} CLP\n"
        f"💶 *Euro*: ${v['euro']:,.2f} CLP\n"
        f"🏛️ *UTM*: ${v['utm']:,.2f} CLP"
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def convertir_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("⚠️ Uso correcto: `/convertir 100 usd` o `/convertir 5.5 uf`", parse_mode="Markdown")
        return

    try:
        monto = float(context.args[0].replace(",", "."))
        tipo = context.args[1]
        res = convertir_moneda(monto, tipo)
        
        if res:
            await update.message.reply_text(
                f"🔀 *Conversión de Divisa*\n\n"
                f"👉 *{res['original']}* = *{res['clp']}*\n"
                f"*(Tasa actual: ${res['tasa']:,.2f} CLP)*",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text("⚠️ Moneda no soportada. Usa `usd`, `uf` o `eur`.")
    except ValueError:
        await update.message.reply_text("⚠️ Por favor ingresa un monto numérico válido. Ej: `/convertir 15000 usd`", parse_mode="Markdown")

async def recordar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto_nota = " ".join(context.args)
    if not texto_nota:
        await update.message.reply_text("⚠️ Uso: `/recordar Comprar café y revisar servidor`", parse_mode="Markdown")
        return

    user_id = update.message.from_user.id
    conn = sqlite3.connect("/root/agentes-ia/notas.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notas (user_id, texto) VALUES (?, ?)", (user_id, texto_nota))
    conn.commit()
    conn.close()

    await update.message.reply_text(f"✅ *Nota guardada:* \"{texto_nota}\"", parse_mode="Markdown")

async def notas_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    conn = sqlite3.connect("/root/agentes-ia/notas.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, texto, fecha FROM notas WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cursor.fetchall()
    conn.commit()
    conn.close()

    if not rows:
        await update.message.reply_text("📭 No tienes notas ni recordatorios guardados.")
        return

    mensaje = "📝 *Tus Notas y Recordatorios:*\n\n"
    for row in rows:
        mensaje += f"• `{row[0]}`: {row[1]}\n"

    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def borrarnotas_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    conn = sqlite3.connect("/root/agentes-ia/notas.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notas WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

    await update.message.reply_text("🗑️ Se han eliminado todas tus notas.")

async def saludo_matutino(context: ContextTypes.DEFAULT_TYPE):
    v = obtener_valores()
    p = obtener_proximo_partido_nublense()
    linea_nublense = formatear_saludo_matutino_nublense(p)
    resumen_noticias = obtener_resumen_matutino_noticias()

    mensaje = (
        f"🌅 *¡Buenos días! Tu Resumen Diario*\n\n"
        f"💵 *Dólar*: ${v['dolar']:,.2f} CLP\n"
        f"📈 *UF*: ${v['uf']:,.2f} CLP\n"
        f"💶 *Euro*: ${v['euro']:,.2f} CLP\n\n"
        f"{linea_nublense}\n"
        f"📰 *Titulares del Día:*\n\n"
        f"{resumen_noticias}\n\n"
        f"¡Que tengas un excelente día!"
    )
    await context.bot.send_message(chat_id=CHAT_ID, text=mensaje, parse_mode="Markdown", disable_web_page_preview=True)

if __name__ == "__main__":
    print("🚀 Iniciando el Bot de Telegram...", flush=True)
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CommandHandler("nublense", nublense_cmd))
    app.add_handler(CommandHandler("buscar", buscar_cmd))
    app.add_handler(CommandHandler("proyectos", proyectos_cmd))
    app.add_handler(CommandHandler("desplegar", desplegar_cmd))
    app.add_handler(CommandHandler("noticias", noticias_cmd))
    app.add_handler(CommandHandler("valores", valores_ahora))
    app.add_handler(CommandHandler("convertir", convertir_cmd))
    app.add_handler(CommandHandler("recordar", recordar_cmd))
    app.add_handler(CommandHandler("notas", notas_cmd))
    app.add_handler(CommandHandler("borrarnotas", borrarnotas_cmd))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

    if CHAT_ID:
        zona = pytz.timezone("America/Santiago")
        app.job_queue.run_daily(
            saludo_matutino,
            time=datetime.time(hour=7, minute=30, tzinfo=zona)
        )

    print("✅ Bot escuchando mensajes en tiempo real...", flush=True)
    app.run_polling()
