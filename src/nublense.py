from local_sports_api import obtener_fixture_local_nublense, obtener_estado_partido_en_vivo

def obtener_proximo_partido_nublense():
    """
    Obtiene la información del próximo partido de Ñublense desde la API Local.
    """
    data = obtener_fixture_local_nublense()
    info = data["proximo_partido"]
    
    return {
        "fecha": info["fecha_formateada"],
        "dias_faltantes": info["dias_faltantes"],
        "rival": info["rival"],
        "estadio": info["estadio"],
        "hora": info["hora"],
        "competicion": info["competicion"]
    }

def formatear_saludo_matutino_nublense(partido_info):
    """
    Formatea la sección de Ñublense para incluir en el saludo matutino.
    """
    dias = partido_info["dias_faltantes"]
    if dias == 0:
        texto_dias = "🔴⚽ ¡HOY JUEGA ÑUBLENSE!"
    elif dias == 1:
        texto_dias = "⚽ ¡MAÑANA JUEGA ÑUBLENSE!"
    else:
        texto_dias = f"Faltan {dias} días para el próximo partido de Ñublense"
    
    linea = (
        f"⚽ *Próximo Partido de Ñublense:*\n"
        f"👉 _{texto_dias}_\n"
        f"📅 {partido_info['fecha']} | Ñublense vs {partido_info['rival']} ({partido_info['hora']})\n"
        f"🏟️ {partido_info['estadio']}\n"
    )
    return linea

def obtener_resumen_partido_en_vivo_local():
    """
    Obtiene el estado en vivo o el último resultado del partido de Ñublense.
    """
    vivo = obtener_estado_partido_en_vivo()
    
    resumen = (
        f"🔴 *Marcador Partido ({vivo['estado']})*\n\n"
        f"⚽ *{vivo['local']} {vivo['goles_local']} - {vivo['goles_visitante']} {vivo['visitante']}*\n"
        f"⏱️ Minuto: {vivo['minuto']}'\n\n"
        f"📌 *Eventos del Partido:*\n"
    )
    for e in vivo["eventos"]:
        resumen += f"• Min {e['minuto']}': {e['tipo']} de {e['jugador']} ({e['equipo']})\n"
        
    return resumen

if __name__ == "__main__":
    p = obtener_proximo_partido_nublense()
    print("--- SALUDO MATUTINO ---")
    print(formatear_saludo_matutino_nublense(p))
    print("\n--- MARCADOR EN VIVO ---")
    print(obtener_resumen_partido_en_vivo_local())
