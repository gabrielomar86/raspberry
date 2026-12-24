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
from email.mime.text import MIMEText

GPIO.setwarnings(False)

GPIO.setmode(GPIO.BCM)

#Puertas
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

#Control remoto RFID
#Boton A
GPIO.setup(5, GPIO.IN)
#Boton B
GPIO.setup(6, GPIO.IN)
#Boton C
GPIO.setup(12, GPIO.IN)
#Boton D
GPIO.setup(13, GPIO.IN)
GPIO.setup(25, GPIO.OUT)
GPIO.output(25, False)

#Pulso Salida Arduino
GPIO.setup(18, GPIO.OUT)

#Activacion Seguros Puertas
GPIO.setup(23, GPIO.OUT)
#Bloqueo Central 
GPIO.setup(17, GPIO.OUT)
#Desactivacion Seguros
GPIO.setup(24, GPIO.OUT)

#Sirena
GPIO.setup(21, GPIO.OUT)

#Sensor de Sonido
print("Inicia Sensor Sonido")
pir = MotionSensor (4)


#Bluetooth Configurations
#Bluetooth Sockets
server_sock = BluetoothSocket( RFCOMM )
server_sock.bind(("",PORT_ANY))
server_sock.listen(1)
#Abrir Socket Bluetooth
port = server_sock.getsockname()[1]
#Identificador de servicio
uuid = "94f39d29-7d6d-437d-973b-fba39e49d4ee"

def get_value():
    global gData
    return gData

def set_value(new_value):
    global gData
    gData = new_value
    
#Variables globales para ejecucion de hilos
gData = "T"
gBotonA = "D"

#Funcion para emitir sonido pasando el tiempo de actividad
def Sonido(tiempo):
    GPIO.output(21, True)
    sleep(tiempo)
    GPIO.output(21, False)
        
#Funciones para cada boton del control remoto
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

def EnviarMensajeBT(mensaje):
    	    try:
                client_sock.send(mensaje)
	    except: # catch *all* exceptions
                e = sys.exc_info()[0]
	    	print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )

#Funcion para activar todos los controles de las puertas
def Activar(conSonido):
	
	gData = "A"
        set_value("A")	
	if conSonido == True:
		Sonido(0.3)		
        sleep(3)
	#Crea hilos de ejecucion
	#Puertas
	p1 = threading.Thread(target=Puerta1)
	p2 = threading.Thread(target=Puerta2)
	p3 = threading.Thread(target=Puerta3)
	p4 = threading.Thread(target=Puerta4)
	pd = threading.Thread(target=PuertaDelantera)
	pt = threading.Thread(target=PuertaTrasera)
        ss = threading.Thread(target=sensorsonido)

	#Ejecuta Hilos
	p1.start()
	p2.start()
	p3.start()
	p4.start()
	pd.start()
	pt.start()
	ss.start()

        #Bloque Central
	GPIO.output(17, True)
	#Seguros Puertas
	GPIO.output(23, True)
	sleep(3)
	GPIO.output(23, False)

#Funcion para desactivar todos los hilos
def Desactivar():
        print("Desactiva Alarma")
	gData = "D"
	set_value("D")	
	Sonido(0.3)
	sleep(0.1)
	Sonido(0.3)

	GPIO.output(17, False)
	GPIO.output(24, True)
	sleep(3)
	GPIO.output(24, False)
        tm = threading.Thread(target=Temporizador)
        tm.start()

def Temporizador():
    print("Inicializa Temporizador")
    sleep(25)
    Activar(True)
    
#Camara
def TomaFoto():
        #Camara
        print("Inicia Camara")
        EnviarMensajeBT("Inicia Camara")
        camera = picamera.PiCamera()
    
        try:
            print("Toma Foto")
            EnviarMensajeBT("Toma Foto")
            camera.start_preview()
            sleep(2)
            camera.capture('/home/pi/pybluez/examples/simple/Foto_Ladron.jpg')
            camera.stop_preview()
        except: # catch *all* exceptions
            e = sys.exc_info()[0]
            print( "<p>Error Envio Tomar Fotos: %s</p>" % e )
        finally:
            EnviarMensajeBT("Cierra Camara")
            print("cierra camara")
            camera.close()

#Envio de Correo
def EnvioCorreo():
        try:
            #Datos para el smtp de correo gmail.
            to = "CHANGE_ME@example.com"
            gmail_user = "CHANGE_ME"
            gmail_pwd = "CHANGE_ME"
            smtp = "smtp.gmail.com"

            # Creamos objeto Multipart, quien sera el recipiente que enviaremos
            msg = MIMEMultipart()
            msg['From'] = gmail_user
            msg['To'] = to
            msg['Subject'] = "Alerta de Alarma.!!"

            html = """\
            <html>
              <head></head>
              <body>
                <p><B>ALERTA</B><br>
                   ROBO EN PROGRESO<br>
                   <a href="http://maps.google.com/maps?f=q&q=(0.0,0.0)">Visualizar en GoogleMaps.</a>.
                </p>
              </body>
            </html>
            """
            mensaje = MIMEText(html, 'html')
            msg.attach(mensaje)
            # Adjuntamos Imagen
            file = open("/home/pi/pybluez/examples/simple/Foto_Ladron.jpg", "rb")
            attach_image = MIMEImage(file.read())
            attach_image.add_header('Content-Disposition', 'attachment; filename = "Foto_Ladron.png"')
            msg.attach(attach_image)
            
            print("Se conecta al smtp")
            EnviarMensajeBT("Se conecta al smtp")
            smtpserver = smtplib.SMTP(smtp, 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo
            smtpserver.login(gmail_user, gmail_pwd)
            
            print("Envia Correo")
            EnviarMensajeBT("Envia Correo")
            smtpserver.sendmail(gmail_user, to, msg.as_string())
            smtpserver.close()
            EnviarMensajeBT("Cierra Smtp")
            print("Cierra Smtp")
        except: # catch *all* exceptions
            e = sys.exc_info()[0]
            print( "<p>Error Envio Correo: %s</p>" % e )

#Funcion Pulsador
def Puerta1():
    print("Puerta Izquierda Delantera")
    EnviarMensajeBT("Puerto Izquierda Delantera")
    sleep(9)
    while True:
        gData = get_value()
        input_state = GPIO.input(27)

        if input_state == False:
	    #Envio datos por bluetooth
	    try:
                client_sock.send("P1")
	    except: # catch *all* exceptions
                e = sys.exc_info()[0]
	    	print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )
			
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
		
        if gData == "D":
            break

def Puerta2():
    print("Puerta Derecha Delantera")
    EnviarMensajeBT("Puerto Derecha Delantera")
    sleep(9)
    while True:
        input_state = GPIO.input(22)
        if input_state == False:
            #Envio datos por bluetooth
            try:
                client_sock.send("P2")
            except: # catch *all* exceptions
                e = sys.exc_info()[0]
                print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )
				
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
			
        if gData == "D":
            break

def Puerta3():
    print("Puerta Trasera Izquierda")
    EnviarMensajeBT("Puerto Trasera Izquierda")
    sleep(9)
    while True:
        input_state = GPIO.input(16)
        if input_state == False:
            #Envio datos por bluetooth
            try:
                client_sock.send("P3")
            except: # catch *all* exceptions
                e = sys.exc_info()[0]
                print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )				
			
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
			
        if gData == "D":
            break

def Puerta4():
    print("Puerta Trasera Derecha")
    EnviarMensajeBT("Puerto Trasera Derecha")
    sleep(9)
    while True:
        input_state = GPIO.input(20)
        if input_state == False:
            #Envio datos por bluetooth
            try:
                client_sock.send("P4")
            except: # catch *all* exceptions
                e = sys.exc_info()[0]
                print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )				
			
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
			
        if gData == "D":
            break
        
def PuertaTrasera():
    print("Puerta Trasera")
    EnviarMensajeBT("Puerta Trasera")
    sleep(9)
    while True:
        input_state = GPIO.input(19)
        if input_state == False:
            #Envio datos por bluetooth
            try:
                client_sock.send("PT")
            except: # catch *all* exceptions
                e = sys.exc_info()[0]
                print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )
				
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
			
        if gData == "D":
            break

def PuertaDelantera():
    print("Puerta Delantera")
    EnviarMensajeBT("Puerta Delantera")
    sleep(9)
    while True:
        input_state = GPIO.input(26)
        if input_state == False: 
            #Envio datos por bluetooth
            try:
                client_sock.send("PD")
            except: # catch *all* exceptions
                e = sys.exc_info()[0]
                print( "<p>Error Envio Datos Bluetooth: %s</p>" % e )				
			
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()
			
        if gData == "D":
            break
        
def sensorsonido():
    print('Activa Sensor Sonido')
    EnviarMensajeBT("Sensor Sonido")
    sleep(9)
    while True:    
        input_state = GPIO.input(4)
        if input_state == True:      
            print('sonido detectado')
            GPIO.output(18, True)
            sleep(1)
            GPIO.output(18, False)
			
            Sonido(30)
            TomaFoto()
            EnvioCorreo()            
        if gData == "D":
            break
            
#Creo hilos por cada boton del Control remoto
ba = threading.Thread(target=ControlA)
bb = threading.Thread(target=ControlB)
bc = threading.Thread(target=ControlC)
bd = threading.Thread(target=ControlD)
tm = threading.Thread(target=Temporizador)

print("inicializa Botones")
ba.start()
bb.start()
bc.start()
bd.start()
tm.start()
print("Finaliza inicializa Botones")

#Inicializo Servidor Bluetooth
advertise_service( server_sock, "Servidor",
                   service_id = uuid,
                   service_classes = [ uuid, SERIAL_PORT_CLASS ],
                   profiles = [ SERIAL_PORT_PROFILE ], 
					#protocols = [ OBEX_UUID ] 
                    )
                   
print("Esperando por conexion de Dispositivo en puerto: %d" % port)

client_sock, client_info = server_sock.accept()
print("Conexion aceptada con el dispositivo: ", client_info)
    
#Hilo de ejecucion
try:
    while True:
        
        data = client_sock.recv(1024)
        
        if len(data) == 0: break

        if data == "A":
			print("Activado [%s]" % data)
			Activar(True)
			
        if data == "D":
			Desactivar()
			GPIO.output(17, False)
			print("Desactivado [%s]" % data)

except IOError:
    GPIO.cleanup()
    client_sock.close()
    server_sock.close()
    pass

finally:
    print("Desconectado")
    GPIO.cleanup()
    client_sock.close()
    server_sock.close()
    print("Todo ok.!")
