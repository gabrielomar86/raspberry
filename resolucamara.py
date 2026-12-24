import time
import picamera
 
with picamera.PiCamera() as picam:
    picam.resolution = (2592, 1944)
    picam.start_preview()
    time.sleep(3)
    picam.capture('foto.jpg',resize=(1024,768))
    picam.stop_preview()
    picam.close()
