import requests

def obtener_valores():
    try:
        url = "https://www.mindicador.cl/api"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        return {
            "dolar": data["dolar"]["valor"],
            "uf": data["uf"]["valor"],
            "euro": data.get("euro", {}).get("valor", 0),
            "utm": data.get("utm", {}).get("valor", 0)
        }
    except Exception as e:
        print(f"Error obteniendo indicadores: {e}")
        return {"dolar": 0, "uf": 0, "euro": 0, "utm": 0}

def convertir_moneda(monto: float, tipo: str) -> dict:
    valores = obtener_valores()
    tipo = tipo.lower().strip()
    
    if tipo in ["usd", "dolar", "dólar"]:
        total_clp = monto * valores["dolar"]
        return {"original": f"${monto:,.2f} USD", "clp": f"${total_clp:,.0f} CLP", "tasa": valores["dolar"]}
    elif tipo in ["uf"]:
        total_clp = monto * valores["uf"]
        return {"original": f"{monto:,.2f} UF", "clp": f"${total_clp:,.0f} CLP", "tasa": valores["uf"]}
    elif tipo in ["eur", "euro"]:
        total_clp = monto * valores["euro"]
        return {"original": f"€{monto:,.2f} EUR", "clp": f"${total_clp:,.0f} CLP", "tasa": valores["euro"]}
    else:
        return None

if __name__ == "__main__":
    valores = obtener_valores()
    print(f"Dólar: ${valores['dolar']}")
    print(f"UF: ${valores['uf']}")
    print(f"Euro: ${valores['euro']}")