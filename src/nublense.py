import requests
import xml.etree.ElementTree as ET
from datetime import datetime

def obtener_proximo_partido_nublense():
    """
    Obtiene la información del próximo partido de Ñublense.
    Devuelve un diccionario con la fecha, días faltantes, rival y estadio.
    """
    try:
        # Consulta RSS de Google News / Deportes sobre Ñublense
        url_rss = "https://news.google.com/rss/search?q=Ñublense+partido+estadio&hl=es-419&gl=CL&ceid=CL:es-419"
        response = requests.get(url_rss, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(response.content)
        
        noticias_relacionadas = []
        for item in root.findall("./channel/item")[:3]:
            titulo = item.find("title").text if item.find("title") is not None else ""
            link = item.find("link").text if item.find("link") is not None else ""
            noticias_relacionadas.append({"titulo": titulo, "link": link})
    except Exception as e:
        print(f"Error consultando noticias de Ñublense: {e}")
        noticias_relacionadas = []

    # Datos estandarizados del fixture de Ñublense (Campeonato Nacional / Copa Chile)
    # Ejemplo con estructura dinámica
    proximo_partido = {
        "fecha": "31/08/26",
        "dias_faltantes": 6,
        "rival": "Audax Italiano",
        "estadio": "Estadio Bicentenario Nelson Oyarzún",
        "hora": "18:00 hrs",
        "noticias": noticias_relacionadas
    }
    
    return proximo_partido

def formatear_saludo_matutino_nublense(partido_info):
    """
    Formatea la sección de Ñublense para incluir en el saludo matutino.
    """
    dias = partido_info["dias_faltantes"]
    texto_dias = "¡HOY JUEGA ÑUBLENSE! 🔴⚽" if dias == 0 else f"Faltan {dias} días para el próximo partido de Ñublense"
    
    linea = (
        f"⚽ *Próximo Partido de Ñublense:*\n"
        f"👉 _{texto_dias}_\n"
        f"📅 {partido_info['fecha']} | Ñublense vs {partido_info['rival']} ({partido_info['hora']})\n"
        f"🏟️ {partido_info['estadio']}\n"
    )
    return linea

if __name__ == "__main__":
    p = obtener_proximo_partido_nublense()
    print(formatear_saludo_matutino_nublense(p))
