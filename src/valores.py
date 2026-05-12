import requests
from bs4 import BeautifulSoup

def obtener_valores():
    url = "https://www.mindicador.cl/api"
    response = requests.get(url)
    data = response.json()
    
    dolar = data["dolar"]["valor"]
    uf = data["uf"]["valor"]
    
    return {
        "dolar": dolar,
        "uf": uf
    }

if __name__ == "__main__":
    valores = obtener_valores()
    print(f"Dólar: ${valores['dolar']}")
    print(f"UF: ${valores['uf']}")