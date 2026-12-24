import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setup(4, GPIO.IN)
GPIO.setup(17, GPIO.OUT)

while True:
    input_state = GPIO.input(4)
    if input_state == True:      
        GPIO.output(17, GPIO.HIGH)
        print('sonido detectado')
        time.sleep(0.5)
        GPIO.output(17, False)
