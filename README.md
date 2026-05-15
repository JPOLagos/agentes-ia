# Agente IA - Bot de Telegram con Ollama

Bot de Telegram con inteligencia artificial que corre 100% local usando Ollama y LangChain.

## ¿Qué hace?
- Conversa con cualquier persona desde Telegram usando IA
- Consulta el valor del dólar y la UF en tiempo real
- Envía un saludo automático cada mañana a las 8:00 AM con los valores del día

## Requisitos
- macOS con chip M1/M2
- Python 3.11.9
- Ollama instalado con el modelo llama3.2
- Token de bot de Telegram (BotFather)

## Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/JPOLagos/agentes-ia.git
cd agentes-ia
```

### 2. Instalar Ollama y el modelo
Descarga Ollama desde https://ollama.com/download e instala el modelo:
```bash
ollama pull llama3.2
```

### 3. Crear el entorno virtual
```bash
python3.11 -m venv venv --without-pip
source venv/bin/activate
venv/bin/pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crea un archivo `.env` en la raíz del proyecto:
TELEGRAM_TOKEN=tu_token_de_telegram
TELEGRAM_CHAT_ID=tu_chat_id

### 5. Ejecutar el bot
Asegúrate que Ollama está corriendo, luego:
```bash
source venv/bin/activate
python src/bot_telegram.py
```

## Comandos disponibles
- `/start` - Inicia la conversación
- `/valores` - Consulta el dólar y la UF en tiempo real

## Estructura del proyecto
agentes-ia/
├── src/
│   ├── agente.py          # Agente conversacional base
│   ├── bot_telegram.py    # Bot de Telegram
│   └── valores.py         # Obtiene dólar y UF
├── .env                   # Variables de entorno (no se sube a git)
├── .gitignore
├── .python-version
├── README.md
└── requirements.txt

## Stack tecnológico
- **Python 3.11.9** con pyenv
- **LangChain** - Framework para agentes de IA
- **Ollama** - Ejecuta modelos de IA localmente
- **llama3.2** - Modelo de lenguaje de Meta
- **python-telegram-bot** - Integración con Telegram
- **mindicador.cl** - API para valores financieros chilenos