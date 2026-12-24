import RPi.GPIO as GPIO
import threading
import picamera
from time import sleep
from bluetooth import *
from gpiozero import MotionSensor
from datetime import datetime

#Correo
import smtplib
import mimetypes
from email.MIMEMultipart import MIMEMultipart
from email.MIMEImage import MIMEImage
from email.Encoders import encode_base64

GPIO.setwarnings(False)
#Pulsadores y LEDS
GPIO.setmode(GPIO.BCM)
#Puertas delanteras
GPIO.setup(27, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(22, GPIO.IN, pull_up_down=GPIO.PUD_UP)
#Puertas Traseras
GPIO.setup(16, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(20, GPIO.IN, pull_up_down=GPIO.PUD_UP)
#CAPO
GPIO.setup(26, GPIO.IN, pull_up_down=GPIO.PUD_UP)
#CAJUELA
GPIO.setup(19, GPIO.IN, pull_up_down=GPIO.PUD_UP)
#Boton A
GPIO.setup(5, GPIO.IN)
#B
GPIO.setup(6, GPIO.IN)
#C
GPIO.setup(12, GPIO.IN)
#D
GPIO.setup(13, GPIO.IN)
GPIO.setup(25, GPIO.OUT)
GPIO.output(25, False)
#Pulso Arduino
GPIO.setup(18, GPIO.OUT)

#Seguros Puertas
GPIO.setup(23, GPIO.OUT)
#Vidrios
GPIO.setup(24, GPIO.OUT)
#Bloqueo Central
GPIO.setup(17, GPIO.OUT)

#Sirena
GPIO.setup(21, GPIO.OUT)

#Camaras
pir = MotionSensor (4)
print("Inicia Camara Globalmente")
camera = picamera.PiCamera()

#Bluetooth Sockets
server_sock=BluetoothSocket( RFCOMM )
server_sock.bind(("",PORT_ANY))
server_sock.listen(1)

#Abrir Socket Bluetooth
port = server_sock.getsockname()[1]

#Identificador de servicio
uuid = "94f39d29-7d6d-437d-973b-fba39e49d4ee"

#Variable global para ejecucion de hilos
gData = "T"
gBotonA = "D"

def Sonido(tiempo):
    GPIO.output(21, True)
    sleep(tiempo)
    GPIO.output(21, False)
        
#Funcion Pulsador
def ControlA():
    print("Botono A")
    while True:
	if(GPIO.input(5)):
		Activar(True)
        sleep(0.1)
        
def ControlB():
    print("Botono B")
    while True:
	if(GPIO.input(6)):
		Desactivar()
        sleep(0.1)
        
def ControlC():
    print("Botono C")
    while True:
	if(GPIO.input(12)):
                sleep(0.3)
		Activar(False)
        sleep(0.1)

def ControlD():
    print("Botono D")
    while True:
        
	if(GPIO.input(13)):
                GPIO.output(25, True)
		Sonido(0.3)
		sleep(0.1)
		Sonido(0.3)
		sleep(0.1)
		Sonido(0.3)
                sleep(3)
		GPIO.output(25, False)
        sleep(0.1)

def Activar(conSonido):
        if conSonido == True:
            Sonido(0.3)
            
        gData = "A"

	#Crea hilos de ejecucion
	p1 = threading.Thread(target=Puerta1)
	p2 = threading.Thread(target=Puerta2)
	p3 = threading.Thread(target=Puerta3)
	p4 = threading.Thread(target=Puerta4)
	pd = threading.Thread(target=PuertaDelantera)
	pt = threading.Thread(target=PuertaTrasera)

	c1 = threading.Thread(target=Camara)

	#Ejecuta Hilos
	p1.start()
	p2.start()
	p3.start()
	p4.start()
	pd.start()
	pt.start()
	c1.start()

        #Bloque Central
	GPIO.output(17, True)
        #Vidrios
        GPIO.output(24, True)
        #Seguros Puertas
        GPIO.output(23, True)
        sleep(3)
        GPIO.output(23, False)

def Desactivar():
        Sonido(0.3)
        sleep(0.1)
        Sonido(0.3)
        sleep(0.3)

	GPIO.output(17, False)
	GPIO.output(24, False)
        gData = "D"

#Camara
def TomaFoto():
	print("Toma Foto")
	camera.start_preview()
	sleep(2)
	camera.capture('/home/pi/pybluez/examples/simple/abc.jpg')
	camera.stop_preview()

#Envio de Correo
def EnvioCorreo():
	to = "CHANGE_ME@example.com"
	gmail_user = "CHANGE_ME"
	gmail_pwd = "CHANGE_ME"
        smtp = "smtp.gmail.com"

        # Creamos objeto Multipart, quien sera el recipiente que enviaremos
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to
        msg['Subject'] = "Tu carro esta en buenas manos??"

        # Adjuntamos Imagen
        file = open("/home/pi/pybluez/examples/simple/abc.jpg", "rb")
        attach_image = MIMEImage(file.read())
        attach_image.add_header('Content-Disposition', 'attachment; filename = "ladron.png"')
        msg.attach(attach_image)
        print("Se conecta al smtp")
        smtpserver = smtplib.SMTP(smtp, 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo
        smtpserver.login(gmail_user, gmail_pwd)
        print("Envia Correo")
        smtpserver.sendmail(gmail_user, to, msg.as_string())
        smtpserver.close()
        print("Cierra Smtp")

#Funcion Pulsador
def Puerta1():
    print("Puerta Izquierda Delantera")
    while True:
        input_state = GPIO.input(27)
        if input_state == False:       
            client_sock.send("P1")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
	    TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break

def Puerta2():
    print("Puerta Derecha Delantera")
    while True:
        input_state = GPIO.input(22)
        if input_state == False:       
            client_sock.send("P2")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
            TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break

def Puerta3():
    print("Puerta Trasera Izquierda")
    while True:
        input_state = GPIO.input(16)
        if input_state == False:       
            client_sock.send("P3")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
            TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break

def Puerta4():
    print("Puerta Trasera Derecha")
    while True:
        input_state = GPIO.input(20)
        if input_state == False:       
            client_sock.send("P4")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
            TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break
        
def PuertaTrasera():
    print("Puerta Trasera")
    while True:
        input_state = GPIO.input(19)
        if input_state == False:       
            client_sock.send("PT")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
            TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break

def PuertaDelantera():
    print("Puerta Delantera")
    while True:
        input_state = GPIO.input(26)
        if input_state == False:       
            client_sock.send("PD")
            GPIO.output(18, True)
            sleep(0.1)
            GPIO.output(18, False)
            Sonido(2)
            TomaFoto()
            EnvioCorreo()
        if gData == "D":
            break

#Funcion Camara
def Camara():
    print("Inicializa Camara, esperando sonido..")
        
print("inicializa Boton a")
ba = threading.Thread(target=ControlA)
bb = threading.Thread(target=ControlB)
bc = threading.Thread(target=ControlC)
bd = threading.Thread(target=ControlD)
ba.start()
bb.start()
bc.start()
bd.start()

advertise_service( server_sock, "Servidor",
                   service_id = uuid,
                   service_classes = [ uuid, SERIAL_PORT_CLASS ],
                   profiles = [ SERIAL_PORT_PROFILE ], 
#                   protocols = [ OBEX_UUID ] 
                    )
                   
print("Esperando por conexion en RFCOMM channel %d" % port)

client_sock, client_info = server_sock.accept()
print("Conexion aceptada en ", client_info)

    
#Hilo de ejecucion

try:
    while True:
        
        data = client_sock.recv(1024)
        
        if len(data) == 0: break

        if data == "A":
		print("Activado [%s]" % data)
		gData = data
		Activar(True)
        if data == "D":
		Desactivar()
		GPIO.output(17, False)
		print("Desactivado [%s]" % data)
		gData = data

except IOError:
    GPIO.cleanup()
    pass

print("Desconectado")

GPIO.cleanup()
client_sock.close()
server_sock.close()
print("Todo ok.!")

