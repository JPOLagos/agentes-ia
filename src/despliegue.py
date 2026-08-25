import os
import subprocess
import socket

DEMO_DIR = "/root/demos"

def listar_proyectos_locales():
    """
    Lista las carpetas o repositorios clonados disponibles en la carpeta de demos.
    """
    if not os.path.exists(DEMO_DIR):
        os.makedirs(DEMO_DIR, exist_ok=True)
        
    carpetas = [d for d in os.listdir(DEMO_DIR) if os.path.isdir(os.path.join(DEMO_DIR, d))]
    return carpetas

def obtener_ip_vps():
    try:
        # Intentar obtener la IP pública de la VPS
        import requests
        res = requests.get("https://api.ipify.org", timeout=3)
        return res.text
    except Exception:
        return "IP-VPS"

def desplegar_proyecto(nombre_proyecto: str, puerto: int = 8080) -> dict:
    """
    Simula / ejecuta el despliegue de una carpeta o repositorio HTML/Web en un puerto de la VPS.
    """
    ruta_proyecto = os.path.join(DEMO_DIR, nombre_proyecto)
    
    if not os.path.exists(ruta_proyecto):
        # Crear estructura de demo rápida si no existe
        os.makedirs(ruta_proyecto, exist_ok=True)
        index_file = os.path.join(ruta_proyecto, "index.html")
        if not os.path.exists(index_file):
            with open(index_file, "w") as f:
                f.write(f"<html><body><h1>Demo Proyecto: {nombre_proyecto}</h1><p>Desplegado automáticamente por Agente IA</p></body></html>")

    # Iniciar un servidor HTTP liviano en Python en el puerto solicitado en segundo plano
    cmd = f"nohup python3 -m http.server {puerto} --directory {ruta_proyecto} > /dev/null 2>&1 &"
    os.system(cmd)
    
    ip = obtener_ip_vps()
    url = f"http://{ip}:{puerto}"
    
    return {
        "status": "success",
        "proyecto": nombre_proyecto,
        "puerto": puerto,
        "url": url
    }

if __name__ == "__main__":
    print(desplegar_proyecto("landing-barberia"))
