"""
API Local de Pruebas para Fútbol Chileno (Fixture & En Vivo)
Permite simular el estado de los partidos de Ñublense: Próximo Partido, En Vivo y Finalizado.
"""

from datetime import datetime, timedelta

def obtener_fixture_local_nublense():
    """
    Simula una API local que entrega el calendario y fixture oficial de Ñublense.
    """
    # Fecha simulada del próximo partido (ej: en 3 días)
    fecha_partido = datetime.now() + timedelta(days=3)
    
    return {
        "equipo": "Ñublense",
        "proximo_partido": {
            "rival": "Everton de Viña del Mar",
            "competicion": "Campeonato Nacional 2026",
            "fecha_iso": fecha_partido.strftime("%Y-%m-%d"),
            "fecha_formateada": fecha_partido.strftime("%d/%m/%Y"),
            "hora": "17:30 hrs",
            "estadio": "Estadio Sausalito, Viña del Mar",
            "dias_faltantes": 3
        }
    }

def obtener_estado_partido_en_vivo():
    """
    Simula el estado en vivo de un partido para pruebas de notificaciones de gol.
    """
    return {
        "partido_id": "nub-eve-2026",
        "estado": "FINALIZADO", # Opciones: "NO_INICIADO", "EN_VIVO", "FINALIZADO"
        "minuto": 90,
        "local": "Everton",
        "visitante": "Ñublense",
        "goles_local": 1,
        "goles_visitante": 2,
        "eventos": [
            {"minuto": 23, "tipo": "GOL", "equipo": "Ñublense", "jugador": "Patricio Rubio"},
            {"minuto": 54, "tipo": "GOL", "equipo": "Everton", "jugador": "Matías Campos López"},
            {"minuto": 82, "tipo": "GOL", "equipo": "Ñublense", "jugador": "Lorenzo Reyes"}
        ]
    }

if __name__ == "__main__":
    print("--- FIXTURE LOCAL ---")
    print(obtener_fixture_local_nublense())
    print("\n--- ESTADO EN VIVO LOCAL ---")
    print(obtener_estado_partido_en_vivo())
