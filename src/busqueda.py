import requests
from urllib.parse import quote

def buscar_web(query: str, max_resultados: int = 4) -> str:
    """
    Busca información en la web usando la API libre de DuckDuckGo / HTML parsing.
    Devuelve un resumen de texto de los mejores resultados encontrados.
    """
    try:
        url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=8)
        
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.text, "html.parser")
        
        resultados = []
        for result in soup.find_all("div", class_="result__body")[:max_resultados]:
            title_tag = result.find("a", class_="result__url")
            snippet_tag = result.find("a", class_="result__snippet")
            
            title = title_tag.text.strip() if title_tag else "Sin título"
            snippet = snippet_tag.text.strip() if snippet_tag else ""
            
            if snippet:
                resultados.append(f"• {title}: {snippet}")
                
        if resultados:
            return "\n".join(resultados)
        else:
            return "No se encontraron resultados relevantes en la web."
            
    except Exception as e:
        print(f"Error en búsqueda web: {e}")
        return "Ocurrió un error al consultar la búsqueda web."

if __name__ == "__main__":
    print(buscar_web("clima hoy en Chillan Chile"))
