# camera.py

import cv2
import PIL.Image
from PIL import Image
import numpy as np
import PIL.Image
from PIL import ImageTk
from random import randint
import shutil

class VideoCamera2(object):
    def __init__(self):
        # Using OpenCV to capture from device 0. If you have trouble capturing
        # from a webcam, comment the line below out and use a video file
        # instead.
        
        #Live Video Capture
        ff=open("file.txt","r")
        self.fn=ff.read()
        ff.close()
        self.video = cv2.VideoCapture("video/"+self.fn)
        #self.video = cv2.VideoCapture("video/video_bike2.mp4")
        
        self.k=1

        
    
    def __del__(self):
        self.video.release()
        
    
    def get_frame(self):
        success, image = self.video.read()
        #self.out.write(image)
        self.k+=1
        cv2.imwrite("static/getimg.jpg", image)
        key = cv2.waitKey(200)
        gg="f"+str(self.k)+".jpg"
        shutil.copy("static/getimg.jpg","static/train1/"+gg)
        
        
        if self.fn=="video1.mp4":
            h=1
            while h<=12:

                
                #open the main image and convert it to gray scale image
                #main_image = cv2.imread('static//r7.jpg')
                gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                #open the template as gray scale image
                template = cv2.imread("static/t1/t"+str(h)+".jpg", 0)
                width, height = template.shape[::-1] #get the width and height
                #match the template using cv2.matchTemplate
                match = cv2.matchTemplate(gray_image, template, cv2.TM_CCOEFF_NORMED)
                threshold = 0.8
                position = np.where(match >= threshold) #get the location of template in the image
                j=0
                for point in zip(*position[::-1]): #draw the rectangle around the matched template
                    
                    cv2.putText(image, "Accident Detected", (point[0]+5,point[1]-20), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 1)
                    cv2.rectangle(image, point, (point[0] + width, point[1] + height), (0, 0, 255), 0)
                    print("mt")
                
                    ff=open("cdata.txt","w")
                    ff.write("1")
                    ff.close()
                    j+=1
                h+=1
                
        elif self.fn=="video2.mp4":
            h=13
            while h<=33:
                
                #open the main image and convert it to gray scale image
                #main_image = cv2.imread('static//r7.jpg')
                gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                #open the template as gray scale image
                template = cv2.imread("static/t1/t"+str(h)+".jpg", 0)
                width, height = template.shape[::-1] #get the width and height
                #match the template using cv2.matchTemplate
                match = cv2.matchTemplate(gray_image, template, cv2.TM_CCOEFF_NORMED)
                threshold = 0.8
                position = np.where(match >= threshold) #get the location of template in the image
                j=0

               
                for point in zip(*position[::-1]): #draw the rectangle around the matched template
                   cv2.putText(image, "Accident Detected", (point[0]+5,point[1]-20), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 1)
                   cv2.rectangle(image, point, (point[0] + width, point[1] + height), (0, 0, 255), 0)
                   f1=open("cdata.txt","w")
                   f1.write("1")
                   f1.close()
                   
                   j+=1
                h+=1
        elif self.fn=="video3.mp4":
            h=34
            while h<=58:

                val=""
                #open the main image and convert it to gray scale image
                #main_image = cv2.imread('static//r7.jpg')
                gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                #open the template as gray scale image
                template = cv2.imread("static/t1/t"+str(h)+".jpg", 0)
                width, height = template.shape[::-1] #get the width and height
                #match the template using cv2.matchTemplate
                match = cv2.matchTemplate(gray_image, template, cv2.TM_CCOEFF_NORMED)
                threshold = 0.8
                position = np.where(match >= threshold) #get the location of template in the image
                j=0

            
                

              
                for point in zip(*position[::-1]): #draw the rectangle around the matched template
                    if h<73:
                        cv2.putText(image, "Accident Detected", (point[0]+5,point[1]-20), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 1)
                    cv2.rectangle(image, point, (point[0] + width, point[1] + height), (0, 0, 255), 0)
                    f1=open("cdata.txt","w")
                    f1.write("1")
                    f1.close()
                    j+=1
                h+=1
        
            
        # We are using Motion JPEG, but OpenCV defaults to capture raw images,
        # so we must encode it into JPEG in order to correctly display the
        # video stream.
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()
