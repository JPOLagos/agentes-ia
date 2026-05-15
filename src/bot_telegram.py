import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.ext import JobQueue
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from valores import obtener_valores
import datetime
import pytz

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

llm = ChatOllama(model="llama3.2")
historiales = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("¡Hola! Soy tu agente de IA. ¿En qué te puedo ayudar?")

async def foto_polla(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("8======D")

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    texto = update.message.text

    if user_id not in historiales:
        historiales[user_id] = [
            SystemMessage(content="Eres un asistente útil que responde siempre en español.")
        ]

    historiales[user_id].append(HumanMessage(content=texto))
    respuesta = llm.invoke(historiales[user_id])
    historiales[user_id].append(AIMessage(content=respuesta.content))

    await update.message.reply_text(respuesta.content)

async def valores_ahora(update: Update, context: ContextTypes.DEFAULT_TYPE):
    valores = obtener_valores()
    mensaje = (
        f"💵 Dólar: ${valores['dolar']:,.2f}\n"
        f"📈 UF: ${valores['uf']:,.2f}"
    )
    await update.message.reply_text(mensaje)

async def saludo_matutino(context: ContextTypes.DEFAULT_TYPE):
    valores = obtener_valores()
    mensaje = (
        f"🌅 ¡Buenos días!\n\n"
        f"💵 Dólar: ${valores['dolar']:,.2f}\n"
        f"📈 UF: ${valores['uf']:,.2f}\n\n"
        f"¡Que tengas un excelente día!"
    )
    await context.bot.send_message(chat_id=CHAT_ID, text=mensaje)

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

    # Saludo todos los días a las 8:00 AM
    app.job_queue.run_daily(
    zona = pytz.timezone("America/Santiago")
        saludo_matutino,
        time=datetime.time(hour=11, minute=25, tzinfo=zona)
    )

    print("Bot corriendo...")
    app.add_handler(CommandHandler("valores", valores_ahora))
    app.add_handler(CommandHandler("fotopolla", foto_polla))
    app.run_polling()