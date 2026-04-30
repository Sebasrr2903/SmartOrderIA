from rest_framework.decorators import api_view
from django.shortcuts import render
from rest_framework.response import Response

import speech_recognition as sr #Para reconocer voz
import pyttsx3  #Para hablar/responder
import threading #Para hablar/responder

import openai #IA GPT-OpenAI
import json
import datetime


#Responder por voz
def talk(text):
    engine = pyttsx3.init() 
    #Cambiar la voz
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    #Hablar
    engine.say(text)
    engine.runAndWait()

def talk_in_thread(text): 
    talk_thread = threading.Thread(target=talk, args=(text,))
    talk_thread.start()


#Reconocimiento de voz
def listen_voice():
    listener = sr.Recognizer()
    rec = ""
    try:
        with sr.Microphone() as source:
            print("Escuchando...") #Imprimir por consola (para pruebas)
            voice = listener.listen(source)
            rec = listener.recognize_google(voice, language="es-ES")
            print(rec) #Imprimir por consola (para pruebas)
    except:
        pass

    return rec

#Saludo inicial
def initial_greeting():
    talk_in_thread("Hola, Soy SmartOrderIA, estoy aquí para recibir tu pedido.")



#********INICIO USO DE IA********
#*******CONFIGURACION*******
def load_configuration(file_path='PROYECTODJANGO\ia\config.json'):
    with open(file_path, 'r') as file:
        config = json.load(file)
    return config

#Cargar datos
config = load_configuration()

conversation_history = [
    {"role": "user", "content": config['config']},
    {"role": "user", "content": config['menu']}
]

#*******ENTRENAMIENTO*******
def load_training_data(file_path='PROYECTODJANGO\ia\dataTraining.json'):
    with open(file_path, 'r') as file:
        training = json.load(file)
    return training

#Cargar datos
training_data = load_training_data()

conversation_history.extend(training_data)


#*******GUARDAR ORDEN*******
def save_order(order_text):
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    filename = f"PROYECTODJANGO\ordenes\orden_{timestamp}.txt"

    with open(filename, 'a') as file:
        file.write(order_text + '\n')


#*******GENERAR RESPUESTAS*******
def generate_response(prompt):
    global conversation_history

    #Validar final de orden
    prompt = prompt.lower()
    if 'orden completa' in prompt:
        #Guardar orden y salir
        request_message = {"role": "user", "content": "Dame toda la orden actual incluyendo el precio total y el nombre del cliente, sin nada más y en un formato de orden."}

        order_response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages= conversation_history + [request_message]
        )
        order = order_response.choices[0].message['content']
        save_order(order)

        finalMessage = "¡Gracias por comprar!, orden completa."
        return finalMessage
        

    #Sino ha saldio sigue el camino normal
    #Añidir el mensaje al hitorial
    conversation_history.append({"role": "user", "content": prompt})

    openai.api_key = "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"

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=conversation_history
    )

    # Obtener la respuesta del asistente/cajero
    assistant_response = response.choices[0].message['content']
    
    # Añadir la respuesta del asistente al historial
    conversation_history.append({"role": "assistant", "content": assistant_response})
    
    print(assistant_response)  # Imprimir por consola (para pruebas)
    return assistant_response
#********FIN USO DE IA********




#Enviar a html
@api_view(['POST'])
def process_order(request):
    #Recibir orden
    orden = listen_voice() #Captar voz

    #Procesar orden
    response_text = generate_response(orden)

    #Enviar orden
    talk_in_thread(response_text)

    #Enviar para mostrar en html de prueba
    return Response({'response': response_text})


def index(request):
    #Se debe usar solamente para abrir
    initial_greeting()
    return render(request, 'index.html')

def home(request):
    #Se debe usar solamente para abrir
    return render(request, 'home.html')