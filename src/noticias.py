import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote

# Feeds de Google News RSS por categoría (en español)
TOPICOS = {
    "economia": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=es-419&gl=CL&ceid=CL:es-419",
    "ciencia": "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=es-419&gl=CL&ceid=CL:es-419",
    "deportes": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=es-419&gl=CL&ceid=CL:es-419",
    "mundo": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=es-419&gl=CL&ceid=CL:es-419",
    "chile": "https://news.google.com/rss?hl=es-419&gl=CL&ceid=CL:es-419"
}

def obtener_noticias_rss(url_rss, limite=2):
    noticias = []
    try:
        response = requests.get(url_rss, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(response.content)
        
        for item in root.findall("./channel/item")[:limite]:
            titulo = item.find("title").text if item.find("title") is not None else "Sin título"
            link = item.find("link").text if item.find("link") is not None else ""
            
            # Limpiar nombre del medio en el título si viene con formato 'Título - Fuente'
            if " - " in titulo:
                titulo_limpio = titulo.rsplit(" - ", 1)[0]
                fuente = titulo.rsplit(" - ", 1)[1]
            else:
                titulo_limpio = titulo
                fuente = "Noticias"

            noticias.append({
                "titulo": titulo_limpio,
                "link": link,
                "fuente": fuente
            })
    except Exception as e:
        print(f"Error obteniendo RSS {url_rss}: {e}")
    return noticias

def obtener_resumen_matutino_noticias(categorias=None):
    if not categorias:
        categorias = ["chile", "economia", "ciencia", "deportes", "mundo"]

    resumen = []
    iconos = {
        "chile": "🇨🇱 *Chile*",
        "economia": "📈 *Economía*",
        "ciencia": "🔬 *Ciencia y Tecnología*",
        "deportes": "⚽ *Deportes*",
        "mundo": "🌐 *Mundo*"
    }

    for cat in categorias:
        if cat in TOPICOS:
            items = obtener_noticias_rss(TOPICOS[cat], limite=2)
            if items:
                seccion = f"{iconos.get(cat, cat.capitalize())}:\n"
                for item in items:
                    seccion += f"• [{item['titulo']}]({item['link']}) _({item['fuente']})_\n"
                resumen.append(seccion)

    return "\n".join(resumen)

if __name__ == "__main__":
    print(obtener_resumen_matutino_noticias())
