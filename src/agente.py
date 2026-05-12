from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Creamos el modelo
llm = ChatOllama(model="llama3.2")

# Mensaje de sistema: define la personalidad del agente
historial = [
    SystemMessage(content="Eres un asistente técnico experto en Python y desarrollo de software. Respondes siempre en español, de forma clara y concisa.")
]

print("Agente listo. Escribe 'salir' para terminar.\n")

while True:
    entrada = input("Tú: ")
    
    if entrada.lower() == "salir":
        print("Agente: ¡Hasta luego!")
        break
    
    historial.append(HumanMessage(content=entrada))
    respuesta = llm.invoke(historial)
    historial.append(AIMessage(content=respuesta.content))
    
    print(f"Agente: {respuesta.content}\n")