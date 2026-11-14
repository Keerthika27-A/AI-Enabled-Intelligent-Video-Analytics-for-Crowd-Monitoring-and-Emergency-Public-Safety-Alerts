# camera.py

import cv2
import PIL.Image
from PIL import Image
import numpy as np
import PIL.Image
from PIL import ImageTk
from random import randint
import shutil

class VideoCamera3(object):
    def __init__(self):
        # Using OpenCV to capture from device 0. If you have trouble capturing
        # from a webcam, comment the line below out and use a video file
        # instead.
        
        #Live Video Capture
        self.video = cv2.VideoCapture(0)
        self.k=1

        
    
    def __del__(self):
        self.video.release()
        
    
    def get_frame(self):
        success, image = self.video.read()
        #self.out.write(image)
        self.k+=1
        cv2.imwrite("static/getimg.jpg", image)
        
        
            
        # We are using Motion JPEG, but OpenCV defaults to capture raw images,
        # so we must encode it into JPEG in order to correctly display the
        # video stream.
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()
