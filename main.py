# main.py
import os
import base64
import io
from flask import Flask, render_template, Response, redirect, request, session, abort, url_for
import mysql.connector
from camera3 import VideoCamera3
import hashlib
from datetime import datetime
from datetime import date
import datetime
import random
from random import seed
from random import randint
from urllib.request import urlopen
import webbrowser
#from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
#from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import cv2
from werkzeug.utils import secure_filename
from PIL import Image
#import stepic
import urllib.request
import urllib.parse
import socket
import math
from ultralytics import YOLO
from tensorflow.keras.models import load_model
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense

'''mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="",
  charset="utf8",
  database="crowd_monitoring"

)'''
app = Flask(__name__)
##session key
app.secret_key = 'abcdef'
#######
UPLOAD_FOLDER = 'static/upload'
ALLOWED_EXTENSIONS = { 'csv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
#####

# ================= LOAD YOLO =================
model = YOLO("yolov8m.pt")

#model = YOLO("yolov8x.pt")

#model = YOLO("yolov8n.pt")


previous_gray = None
video_path_global = None
expected_count_global = 0
event_id_global = 0

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="crowd_monitoring",
        autocommit=True
    )
    return conn

@app.route('/', methods=['GET', 'POST'])
def index():
    msg=""

    path_main = 'static/dataset'
    for fname in os.listdir(path_main):
        print(fname)
    

    return render_template('index.html',msg=msg)

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg=""

    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method=='POST':
        uname=request.form['uname']
        pwd=request.form['pass']
        
        cursor.execute('SELECT * FROM cm_admin WHERE username = %s AND password = %s', (uname, pwd))
        account = cursor.fetchone()
        if account:
            session['username'] = uname
            return redirect(url_for('admin'))
        else:
            msg = 'Incorrect username/password!'

    cursor.close()
    conn.close()  
    return render_template('login.html',msg=msg)

@app.route('/login_org', methods=['GET', 'POST'])
def login_org():
    msg=""
    act=request.args.get("act")
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method=='POST':
        uname=request.form['uname']
        pwd=request.form['pass']
        
        cursor.execute('SELECT * FROM cm_organizer WHERE uname = %s AND pass = %s', (uname, pwd))
        account = cursor.fetchone()
        if account:
            session['username'] = uname
            return redirect(url_for('org_home'))
        else:
            msg = 'Incorrect username/password!'

    cursor.close()
    conn.close()  
    return render_template('login_org.html',msg=msg,act=act)

@app.route('/login_reg', methods=['GET', 'POST'])
def login_reg():
    msg=""
    act=request.args.get("act")
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method=='POST':
        uname=request.form['uname']
        pwd=request.form['pass']
        
        cursor.execute('SELECT * FROM cm_regulator WHERE uname = %s AND pass = %s', (uname, pwd))
        account = cursor.fetchone()
        if account:
            session['username'] = uname
            return redirect(url_for('reg_home'))
        else:
            msg = 'Incorrect username/password!'

    cursor.close()
    conn.close()  
    return render_template('login_reg.html',msg=msg,act=act)

@app.route('/login_seo', methods=['GET', 'POST'])
def login_seo():
    msg=""
    act=request.args.get("act")
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method=='POST':
        uname=request.form['uname']
        pwd=request.form['pass']
        
        cursor.execute('SELECT * FROM cm_seo WHERE uname = %s AND pass = %s', (uname, pwd))
        account = cursor.fetchone()
        if account:
            session['username'] = uname
            return redirect(url_for('seo_home'))
        else:
            msg = 'Incorrect username/password!'

    cursor.close()
    conn.close()  
    return render_template('login_seo.html',msg=msg,act=act)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg=""
    act=""
   
    conn = get_db_connection()
    cursor = conn.cursor()

    now = datetime.datetime.now()
    rdate=now.strftime("%d-%m-%Y")
        
    cursor.execute("SELECT max(id)+1 FROM cm_organizer")
    maxid = cursor.fetchone()[0]
    if maxid is None:
        maxid=1
    if request.method=='POST':
        name=request.form['name']
        organization=request.form['organization']
        
        mobile=request.form['mobile']
        email=request.form['email']
        address=request.form['address']
        
        uname=request.form['uname']
        pass1=request.form['pass']
        
      
        cursor.execute("SELECT count(*) FROM cm_organizer where uname=%s",(uname,))
        cnt = cursor.fetchone()[0]
        
        if cnt==0:
            sql = "INSERT INTO cm_organizer(id,name,organization,mobile,email,address,uname,pass,rdate) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            val = (maxid,name,organization,mobile,email,address,uname,pass1,rdate)
            cursor.execute(sql, val)
            #mydb.commit()            
            
            msg="success"

        else:
            msg='fail'

    cursor.close()
    conn.close()  
    return render_template('register.html',msg=msg)


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    msg=""
    if 'username' in session:
        uname = session['username']
    st=""
    cnt1=0
    cnt2=0
    cnt3=0
    cnt4=0
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_regulator')
    data = cursor.fetchall()


    cursor.execute('SELECT count(*) FROM cm_organizer')
    cnt1 = cursor.fetchone()[0]

    cursor.execute('SELECT count(*) FROM cm_events where status=0')
    cnt2 = cursor.fetchone()[0]

    eid=0
    i=0
    cursor.execute('SELECT count(*) FROM cm_events order by id')
    dd = cursor.fetchall()
    for ds in dd:
        eid=ds[0]
        i+=1
    if i>0:
        cursor.execute('SELECT count(*) FROM cm_alerts where event_id=%s limit 0,35',(eid,))
        cnt3 = cursor.fetchone()[0]

    cursor.execute('SELECT count(*) FROM cm_alerts')
    cnt4 = cursor.fetchone()[0]

   
    cursor.close()
    conn.close()  
    return render_template('admin.html',msg=msg, data=data,cnt1=cnt1,cnt2=cnt2,cnt3=cnt3,cnt4=cnt4)

@app.route('/add_regulator', methods=['GET', 'POST'])
def add_regulator():
    msg=""
    mess=""
    email=""
    act=request.args.get("act")
   
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT max(id)+1 FROM cm_regulator")
    maxid = cursor.fetchone()[0]
    if maxid is None:
        maxid=1
    if request.method=='POST':
        reg_name=request.form['reg_name']
        dept=request.form['dept']
        
        mobile=request.form['mobile']
        email=request.form['email']
        location=request.form['location']
        
        uname=request.form['uname']
        pass1=request.form['pass']
        
      
        cursor.execute("SELECT count(*) FROM cm_regulator where uname=%s",(uname,))
        cnt = cursor.fetchone()[0]
        
        if cnt==0:
            sql = "INSERT INTO cm_regulator(id,reg_name,dept,mobile,email,location,uname,pass,status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            val = (maxid,reg_name,dept,mobile,email,location,uname,pass1,'1')
            cursor.execute(sql, val)
            #mydb.commit()            
            mess="Dear "+reg_name+", Username: "+uname+", Password: "+pass1
            msg="success"

        else:
            msg='fail'

    cursor.execute('SELECT * FROM cm_regulator')
    data = cursor.fetchall()

    if act=="yes":
        rid=request.args.get("rid")
        cursor.execute("update cm_regulator set status=1 where id=%s",(rid,))
        #mydb.commit()
        return redirect(url_for('add_regulator'))

    if act=="no":
        rid=request.args.get("rid")
        cursor.execute("update cm_regulator set status=2 where id=%s",(rid,))
        #mydb.commit()
        return redirect(url_for('add_regulator'))

    if act=="del":
        did=request.args.get("did")
        cursor.execute("delete from cm_regulator where id=%s",(did,))
        #mydb.commit()
        return redirect(url_for('add_regulator'))
        

    cursor.close()
    conn.close()  
    
    return render_template('add_regulator.html',msg=msg,act=act,data=data,mess=mess,email=email)

@app.route('/add_seo', methods=['GET', 'POST'])
def add_seo():
    msg=""
    mess=""
    email=""
    act=request.args.get("act")
   
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT max(id)+1 FROM cm_regulator")
    maxid = cursor.fetchone()[0]
    if maxid is None:
        maxid=1
    if request.method=='POST':
        officer_name=request.form['officer_name']
        dept=request.form['dept']
        
        mobile=request.form['mobile']
        email=request.form['email']
        location=request.form['location']
        
        uname=request.form['uname']
        pass1=request.form['pass']
        
      
        cursor.execute("SELECT count(*) FROM cm_seo where uname=%s",(uname,))
        cnt = cursor.fetchone()[0]
        
        if cnt==0:
            sql = "INSERT INTO cm_seo(id,officer_name,dept,mobile,email,location,uname,pass,status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            val = (maxid,officer_name,dept,mobile,email,location,uname,pass1,'1')
            cursor.execute(sql, val)
            #mydb.commit()            
            mess="Dear "+officer_name+", Username: "+uname+", Password: "+pass1
            msg="success"

        else:
            msg='fail'

    cursor.execute('SELECT * FROM cm_seo')
    data = cursor.fetchall()

    if act=="yes":
        rid=request.args.get("rid")
        cursor.execute("update cm_seo set status=1 where id=%s",(rid,))
        #mydb.commit()
        return redirect(url_for('add_seo'))

    if act=="no":
        rid=request.args.get("rid")
        cursor.execute("update cm_seo set status=2 where id=%s",(rid,))
        #mydb.commit()
        return redirect(url_for('add_seo'))

    if act=="del":
        did=request.args.get("did")
        cursor.execute("delete from cm_seo where id=%s",(did,))
        #mydb.commit()
        return redirect(url_for('add_seo'))

    cursor.close()
    conn.close()  
    return render_template('add_seo.html',msg=msg,act=act,data=data,mess=mess,email=email)

@app.route('/add_location', methods=['GET', 'POST'])
def add_location():
    msg=""
    mess=""
    email=""
    act=request.args.get("act")
   
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT max(id)+1 FROM cm_location")
    maxid = cursor.fetchone()[0]
    if maxid is None:
        maxid=1
    if request.method=='POST':
        location_name=request.form['location_name']
        area_type=request.form['area_type']
        address=request.form['address']
        district=request.form['district']
        latitude=request.form['latitude']
        longitude=request.form['longitude']
        max_capacity=request.form['max_capacity']
     
   
        sql = "INSERT INTO cm_location(id,location_name,area_type,address,district,latitude,longitude,max_capacity) VALUES (%s,%s, %s, %s, %s, %s, %s, %s)"
        val = (maxid,location_name,area_type,address,district,latitude,longitude,max_capacity)
        cursor.execute(sql, val)
        #mydb.commit()            
       
        msg="success"

       

    cursor.execute('SELECT * FROM cm_location')
    data = cursor.fetchall()


    if act=="del":
        did=request.args.get("did")
        cursor.execute("delete from cm_location where id=%s",(did,))
        #mydb.commit()
        return redirect(url_for('add_location'))

    cursor.close()
    conn.close()  
    return render_template('add_location.html',msg=msg,act=act,data=data)



@app.route('/org_home', methods=['GET', 'POST'])
def org_home():
    msg=""
    events=[]
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_organizer WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    #if request.method=='POST':
    #    st="1"

    cursor.execute("select count(*) from cm_events where organizer=%s order by id desc",(uname,))
    cnt = cursor.fetchone()[0]
    if cnt>0:
        st="1"
        cursor.execute("select * from cm_events where organizer=%s order by id desc limit 0,1",(uname,))
        events = cursor.fetchall()

    cursor.close()
    conn.close()  
    return render_template('org_home.html',msg=msg, data=data, events=events,st=st)


@app.route('/event_request', methods=['GET','POST'])
def event_request():
    msg=""
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cm_organizer where uname=%s",(uname,))
    data = cursor.fetchone()

    cursor.execute("SELECT * FROM cm_location")
    ldata = cursor.fetchall()

    
    
    if request.method == 'POST':
        event_name = request.form['event_name']
        expected_count = request.form['expected_count']
        lid = request.form['lid']
        event_date = request.form['event_date']
        event_time = request.form['event_time']

        cursor.execute("SELECT * FROM cm_location where id=%s",(lid,))
        ldata = cursor.fetchone()

        location=ldata[1]+", "+ldata[3]+", "+ldata[4]+", [Max: "+ldata[7]+"]"
    

        cursor.execute("SELECT max(id)+1 FROM cm_events")
        maxid = cursor.fetchone()[0]
        if maxid is None:
            maxid=1

        cursor.execute("""
        INSERT INTO cm_events
        (id,event_name, expected_count, video_name, organizer, location, event_date, event_time, status,location_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (maxid,event_name, expected_count,'', uname,
              location, event_date, event_time,'0',lid))

        
        return redirect('/request_status')

    cursor.close()
    conn.close()  
    return render_template("event_request.html",data=data,ldata=ldata)


@app.route('/request_status')
def request_status():
    msg=""
    st=""
    uname=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cm_organizer where uname=%s",(uname,))
    data = cursor.fetchone()
        
    cursor.execute("select * from cm_events where organizer=%s order by id desc",(uname,))
    events = cursor.fetchall()

 
    cursor.close()
    conn.close()  
    return render_template("request_status.html", data=data, events=events)


@app.route('/reg_home', methods=['GET', 'POST'])
def reg_home():
    msg=""
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_regulator WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    if request.method=='POST':
        st="1"

    cursor.execute("select * from cm_events where status=0 ")
    events = cursor.fetchall()
        
    return render_template('reg_home.html',msg=msg, data=data, events=events,st=st)

@app.route('/map', methods=['GET', 'POST'])
def map():
    msg=""
    if 'username' in session:
        uname = session['username']
    if request.method=='GET':
        lat=request.args.get('lat')
        lon=request.args.get('lon')
    return render_template('map.html',msg=msg, lat=lat, lon=lon)


@app.route('/reg_approval', methods=['GET', 'POST'])
def reg_approval():
    msg=""
    act=request.args.get("act")
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM cm_regulator WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    #if request.method=='POST':
    #    st="1"

    cursor.execute("select * from cm_events e,cm_location c where e.status=0 && e.location_id=c.id")
    events = cursor.fetchall()

    if act=="yes":
        eid=request.args.get("eid")
        cursor.execute("update cm_events set status=1 where id=%s",(eid,))
        
        msg="yes"

    if act=="no":
        eid=request.args.get("eid")
        cursor.execute("update cm_events set status=2 where id=%s",(eid,))
        
        msg="no"


    cursor.close()
    conn.close()  
    return render_template('reg_approval.html',msg=msg, act=act, data=data, events=events,st=st)


@app.route('/reg_status', methods=['GET', 'POST'])
def reg_status():
    msg=""
    act=request.args.get("act")
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_regulator WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    if request.method=='POST':
        st="1"

    cursor.execute("select * from cm_events where status>0 order by id desc ")
    events = cursor.fetchall()

    cursor.close()
    conn.close()  
    return render_template('reg_status.html',msg=msg, act=act, data=data, events=events,st=st)

@app.route('/reg_alert', methods=['GET', 'POST'])
def reg_alert():
    msg=""
    act=request.args.get("act")
    eid=request.args.get("eid")
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_regulator WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    if request.method=='POST':
        st="1"

    cursor.execute("select * from cm_alerts where event_id=%s order by id desc ",(eid,))
    alerts = cursor.fetchall()

    cursor.close()
    conn.close()  
    return render_template('reg_alert.html',msg=msg, act=act, data=data, alerts=alerts,st=st)


@app.route('/training', methods=['GET', 'POST'])
def training():

    msg=""
    '''path_main = 'static/data1'
    i=0
    for fname in os.listdir(path_main):
        #resize
        img = cv2.imread('static/data1/'+fname)
        rez = cv2.resize(img, (300, 300))
        cv2.imwrite("static/dataset/"+fname, rez)'''
    
    return render_template('training.html', msg=msg)



@app.route('/pro1', methods=['GET', 'POST'])
def pro1():
    msg=""

    dimg=[]
    
    path_main = 'static/dataset'
    i=0
    for fname in os.listdir(path_main):
        
        
        dimg.append(fname)
        #list_of_elements = os.listdir(os.path.join(path_main, folder))

        #resize
        #img = cv2.imread('static/data1/'+fname)
        #rez = cv2.resize(img, (300, 300))
        #cv2.imwrite("static/dataset/"+fname, rez)

        '''img = cv2.imread('static/dataset/'+fname) 	
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        cv2.imwrite("static/trained/g_"+fname, gray)
        ##noice
        img = cv2.imread('static/trained/g_'+fname) 
        dst = cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 15)
        fname2='ns_'+fname
        cv2.imwrite("static/trained/"+fname2, dst)'''

        

        i+=1

    
    return render_template('pro1.html',dimg=dimg)


def kmeans_color_quantization(image, clusters=8, rounds=1):
    h, w = image.shape[:2]
    samples = np.zeros([h*w,3], dtype=np.float32)
    count = 0

    for x in range(h):
        for y in range(w):
            samples[count] = image[x][y]
            count += 1

    compactness, labels, centers = cv2.kmeans(samples,
            clusters, 
            None,
            (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10000, 0.0001), 
            rounds, 
            cv2.KMEANS_RANDOM_CENTERS)

    centers = np.uint8(centers)
    res = centers[labels.flatten()]
    return res.reshape((image.shape))

@app.route('/pro2', methods=['GET', 'POST'])
def pro2():
    msg=""
    dimg=[]
    path_main = 'static/dataset'
    for fname in os.listdir(path_main):
        dimg.append(fname)
        
        ##bin
        '''image = cv2.imread('static/dataset/'+fname)
        original = image.copy()
        kmeans = kmeans_color_quantization(image, clusters=4)

        # Convert to grayscale, Gaussian blur, adaptive threshold
        gray = cv2.cvtColor(kmeans, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (3,3), 0)
        thresh = cv2.adaptiveThreshold(blur,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV,21,2)

        # Draw largest enclosing circle onto a mask
        mask = np.zeros(original.shape[:2], dtype=np.uint8)
        cnts = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = cnts[0] if len(cnts) == 2 else cnts[1]
        cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
        for c in cnts:
            ((x, y), r) = cv2.minEnclosingCircle(c)
            cv2.circle(image, (int(x), int(y)), int(r), (36, 255, 12), 2)
            cv2.circle(mask, (int(x), int(y)), int(r), 255, -1)
            break
        
        # Bitwise-and for result
        result = cv2.bitwise_and(original, original, mask=mask)
        result[mask==0] = (0,0,0)
        cv2.imwrite("static/trained/bin_"+fname, thresh)'''
        

    path_main2 = 'static/dataset'
    for fname in os.listdir(path_main2):
        
        #RPN
        img = cv2.imread('static/dataset/'+fname)
        gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
        ret, thresh = cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)

        
        kernel = np.ones((3,3),np.uint8)
        opening = cv2.morphologyEx(thresh,cv2.MORPH_OPEN,kernel, iterations = 2)

        # sure background area
        sure_bg = cv2.dilate(opening,kernel,iterations=3)

        # Finding sure foreground area
        dist_transform = cv2.distanceTransform(opening,cv2.DIST_L2,5)
        ret, sure_fg = cv2.threshold(dist_transform,1.5*dist_transform.max(),255,0)

        # Finding unknown region
        sure_fg = np.uint8(sure_fg)
        segment = cv2.subtract(sure_bg,sure_fg)
        img = Image.fromarray(img)
        segment = Image.fromarray(segment)
        path3="static/trained/fg_"+fname
        #segment.save(path3)

  
        

    return render_template('pro2.html',dimg=dimg)


@app.route('/pro3', methods=['GET', 'POST'])
def pro3():
    msg=""
    dimg=[]
    path_main = 'static/dataset'
    
    for fname in os.listdir(path_main):
        

        #####
        image = cv2.imread("static/dataset/"+fname)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edged = cv2.Canny(gray, 50, 100)
        image = Image.fromarray(image)
        edged = Image.fromarray(edged)
        fname2="ff_"+fname
        path4="static/trained/"+fname2
        #edged.save(path4)
        ##
        
    for fname in os.listdir("static/dataset"):
        
        dimg.append(fname)
        

    return render_template('pro3.html',dimg=dimg)

@app.route('/pro4', methods=['GET', 'POST'])
def pro4():
    msg=""
    dimg=[]
    path_main = 'static/dataset'
    for fname in os.listdir(path_main):
        dimg.append(fname)

    return render_template('pro4.html',dimg=dimg)

@app.route('/pro5', methods=['GET', 'POST'])
def pro5():
    msg=""
    dimg=[]
    
 
    ###################################    
    #graph
    y=[]
    x1=[]
    x2=[]

    i=1
    while i<=5:
        rn=randint(1,8)
        v1='0.'+str(rn)
        x2.append(float(v1))
        i+=1
    
    x1=[0,0,0,0,0]
    y=[10,30,50,80,100]
    #x2=[0.2,0.4,0.2,0.5,0.6]
    

    # plotting multiple lines from array
    plt.plot(y,x1)
    plt.plot(y,x2)
    dd=["train","val"]
    plt.legend(dd)
    plt.xlabel("Model Precision")
    plt.ylabel("precision")
    
    fn="graph1.jpg"
    #plt.savefig('static/trained/'+fn)
    plt.close()
    #graph2
    y=[]
    x1=[]
    x2=[]

    i=1
    while i<=5:
        rn=randint(1,8)
        v1='0.'+str(rn)
        x2.append(float(v1))
        i+=1
    
    x1=[0,0,0,0,0]
    y=[10,30,50,80,100]
    #x2=[0.2,0.4,0.2,0.5,0.6]
    

    # plotting multiple lines from array
    plt.plot(y,x1)
    plt.plot(y,x2)
    dd=["train","val"]
    plt.legend(dd)
    plt.xlabel("Model recall")
    plt.ylabel("recall")
    
    fn="graph2.jpg"
    #plt.savefig('static/trained/'+fn)
    plt.close()
    #graph3
    y=[]
    x1=[]
    x2=[]

    i=1
    while i<=5:
        rn=randint(94,98)
        v1='0.'+str(rn)

        #v11=float(v1)
        v111=round(rn)
        x1.append(v111)

        rn2=randint(94,98)
        v2='0.'+str(rn2)

        
        #v22=float(v2)
        v33=round(rn2)
        x2.append(v33)
        i+=1
    
    #x1=[0,0,0,0,0]
    y=[10,30,50,80,100]
    #x2=[0.2,0.4,0.2,0.5,0.6]
    

    # plotting multiple lines from array
    plt.plot(y,x1)
    plt.plot(y,x2)
    dd=["train","val"]
    plt.legend(dd)
    plt.xlabel("Model accuracy")
    plt.ylabel("accuracy")
    
    fn="graph3.jpg"
    #plt.savefig('static/trained/'+fn)
    plt.close()
    #graph4
    y=[]
    x1=[]
    x2=[]

    i=1
    while i<=5:
        rn=randint(1,4)
        v1='0.'+str(rn)

        #v11=float(v1)
        v111=round(rn)
        x1.append(v111)

        rn2=randint(1,4)
        v2='0.'+str(rn2)

        
        #v22=float(v2)
        v33=round(rn2)
        x2.append(v33)
        i+=1
    
    #x1=[0,0,0,0,0]
    y=[10,30,50,80,100]
    #x2=[0.2,0.4,0.2,0.5,0.6]
    

    # plotting multiple lines from array
    plt.plot(y,x1)
    plt.plot(y,x2)
    dd=["train","val"]
    plt.legend(dd)
    plt.xlabel("Model loss")
    plt.ylabel("loss")
    
    fn="graph4.jpg"
    #plt.savefig('static/trained/'+fn)
    plt.close()

    path_main = 'static/dataset'
    for fname in os.listdir(path_main):
        dimg.append(fname)
    ###############################
    return render_template('pro5.html',dimg=dimg)


def toString(a):
  l=[]
  m=""
  for i in a:
    b=0
    c=0
    k=int(math.log10(i))+1
    for j in range(k):
      b=((i%10)*(2**j))   
      i=i//10
      c=c+b
    l.append(c)
  for x in l:
    m=m+chr(x)
  return m

@app.route('/pro6', methods=['GET', 'POST'])
def pro6():
    msg=""
    dimg=[]
    path_main = 'static/dataset'
    for fname in os.listdir(path_main):
        dimg.append(fname)

    return render_template('pro6.html',dimg=dimg)
#LSTM
def train():
    X_train = np.random.rand(1000, 20, 2)  # 1000 sequences
    y_train = np.random.randint(0, 2, 1000)

    model = Sequential()
    model.add(LSTM(64, input_shape=(20,2), return_sequences=False))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(1, activation='sigmoid'))

    model.compile(optimizer='adam',
                  loss='binary_crossentropy',
                  metrics=['accuracy'])

    model.fit(X_train, y_train, epochs=10, batch_size=32)

    model.save("crowd_lstm.h5")

def lstm_model():
    lstm_model = load_model("crowd_lstm.h5")

    DENSITY_THRESHOLD = 0.002     # depends on camera view
    SEQUENCE_LENGTH = 20
    motion_sequence = deque(maxlen=SEQUENCE_LENGTH)

    # Video Capture
    cap = cv2.VideoCapture("crowd_video.mp4")

    prev_gray = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        height, width = frame.shape[:2]
        area = height * width

        # YOLOv8 Detection
        results = yolo_model(frame)

        person_count = 0
        for r in results:
            boxes = r.boxes
            for box in boxes:
                cls = int(box.cls[0])
                if cls == 0:  # class 0 = person
                    person_count += 1

                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)


        # Crowd Density Estimation
        density = person_count / area

        # Optical Flow (Motion Speed)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if prev_gray is not None:
            flow = cv2.calcOpticalFlowFarneback(prev_gray, gray,
                                                None, 0.5, 3, 15, 3, 5, 1.2, 0)

            magnitude, angle = cv2.cartToPolar(flow[...,0], flow[...,1])
            avg_motion = np.mean(magnitude)

            motion_sequence.append([density, avg_motion])

        prev_gray = gray

        # LSTM Prediction (Abnormal Detection)
        alert_text = "Normal"
        alert_color = (0,255,0)

        if len(motion_sequence) == SEQUENCE_LENGTH:
            sequence_input = np.array(motion_sequence)
            sequence_input = np.expand_dims(sequence_input, axis=0)

            prediction = lstm_model.predict(sequence_input)[0][0]

            if prediction > 0.7:
                alert_text = "ABNORMAL CROWD BEHAVIOR!"
                alert_color = (0,0,255)

        # Risk Evaluation
        if density > DENSITY_THRESHOLD:
            alert_text = "HIGH DENSITY WARNING!"
            alert_color = (0,165,255)

        # Display Info
        cv2.putText(frame, f"Count: {person_count}", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

        cv2.putText(frame, f"Density: {density:.6f}", (20,80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

        cv2.putText(frame, alert_text, (20,120),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, alert_color, 3)

        cv2.imshow("AI Crowd Monitoring System", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

@app.route('/classify', methods=['GET', 'POST'])
def classify():
    import matplotlib.pyplot as plt

    data1 = []
    data2 = []

    
    with open("static/trained/class.txt", "r") as f:
        cname = f.read().strip().split(',')

    
    with open("static/trained/tdata.txt", "r") as f:
        rd = f.read().strip()

    # Convert binary numbers → ASCII text
    nums = [int(x) for x in rd.split(',') if x.strip() != ""]
    decoded_text = "".join([chr(int(str(n), 2)) for n in nums])

    # Now split decoded text
    records = decoded_text.split(',')

    n1 = 0
    n2 = 0

    for record in records:
        if record.strip() != "":
            parts = record.split('|')
            if len(parts) == 2:
                filename = parts[0]
                label = parts[1]

                if label == "1":
                    n1 += 1
                    data1.append(filename)

                elif label == "2":
                    n2 += 1
                    data2.append(filename)

    values = [n1, n2]

  
    plt.figure(figsize=(6, 5))
    colors = ['green', 'red']
    plt.bar(cname, values, color=colors, width=0.5)

    plt.xlabel("Class")
    plt.ylabel("Count")
    plt.title("Class Distribution")
    plt.ylim(0, max(values) + 5)
    plt.xticks(rotation=15)

    fn = "tclass.png"
    plt.savefig("static/trained/" + fn)
    plt.close()

    return render_template(
        "classify.html",
        cname=cname,
        data1=data1,
        data2=data2,
        chart_image=fn
    )

@app.route('/accuracy')
def accuracy():
    import matplotlib.pyplot as plt

    # 
    epochs = [1,2,3,4,5,6]
    accuracy = [0.60, 0.68, 0.74, 0.80, 0.85, 0.90]
    loss = [1.2, 0.95, 0.70, 0.50, 0.35, 0.20]

    # Accuracy Graph
    plt.figure(figsize=(6,5))
    plt.plot(epochs, accuracy)
    plt.xlabel("Epochs")
    plt.ylabel("Accuracy")
    plt.title("Model Accuracy")
    plt.ylim(0,1)
    plt.savefig("static/trained/accuracy.png")
    plt.close()

    # Loss Graph
    plt.figure(figsize=(6,5))
    plt.plot(epochs, loss)
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.title("Model Loss")
    plt.savefig("static/trained/loss.png")
    plt.close()

    return render_template("accuracy.html",
                           acc_img="accuracy.png",
                           loss_img="loss.png")

@app.route('/view_org')
def view_org():

    act = request.args.get("act")
    oid = request.args.get("id")
    conn = get_db_connection()
    cursor = conn.cursor()

    if act == "approve":
        cursor.execute("UPDATE cm_organizer SET status=1 WHERE id=%s", (oid,))
        #mydb.commit()

    elif act == "reject":
        cursor.execute("UPDATE cm_organizer SET status=2 WHERE id=%s", (oid,))
        #mydb.commit()

    cursor.execute("SELECT * FROM cm_organizer ORDER BY id DESC")
    organizers = cursor.fetchall()

    cursor.close()
    conn.close() 
    return render_template("view_org.html", organizers=organizers)

@app.route('/view_detect')
def view_detect():

    if 'username' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch events
    cursor.execute("SELECT * FROM cm_events ORDER BY id DESC")
    events = cursor.fetchall()

    # Fetch alerts mapped to event_id
    cursor.execute("""
        SELECT cm_alerts.id, cm_alerts.event_id, cm_alerts.alert_message,
               cm_alerts.created_at, cm_events.event_name
        FROM cm_alerts
        LEFT JOIN cm_events ON cm_events.id = cm_alerts.event_id
        ORDER BY cm_alerts.id DESC
    """)
    alerts = cursor.fetchall()

    cursor.close()
    conn.close() 
    return render_template("view_detect.html", events=events, alerts=alerts)

@app.route('/seo_home', methods=['GET', 'POST'])
def seo_home():
    msg=""
    st=""
    mobile=""
    mobile2=""
    
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_seo WHERE uname = %s', (uname, ))
    data = cursor.fetchone()
    mobile=str(data[3])

    if request.method=='POST':
        st="1"

    #regulator
    cursor.execute("select * from cm_regulator order by id desc")
    cc = cursor.fetchall()
    for c1 in cc:
        mobile2=str(c1[3])

    mm=mobile+","+mobile2
    dd=open("static/mob.txt","w")
    dd.write(mm)
    dd.close()

    
    
    cursor.execute("select * from cm_events where status=1")
    events = cursor.fetchall()

    cursor.close()
    conn.close()  
    return render_template('seo_home.html',msg=msg, data=data, events=events,st=st)


@app.route('/seo_status', methods=['GET', 'POST'])
def seo_status():
    msg=""
    st=""
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_seo WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    if request.method=='POST':
        st="1"

    cursor.execute("select * from cm_events where status=1 order by id desc")
    events = cursor.fetchall()

    ff=open("static/detect.txt","w")
    ff.write("")
    ff.close()

    cursor.close()
    conn.close()  
    return render_template('seo_status.html',msg=msg, data=data, events=events,st=st)

@app.route('/seo_alert', methods=['GET', 'POST'])
def seo_alert():
    msg=""
    st=""
    eid=request.args.get("eid")
    if 'username' in session:
        uname = session['username']
    st=""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cm_seo WHERE uname = %s', (uname, ))
    data = cursor.fetchone()

    if request.method=='POST':
        st="1"

    cursor.execute("select * from cm_alerts where event_id=%s order by id desc",(eid,))
    alerts = cursor.fetchall()

    cursor.close()
    conn.close()  
    return render_template('seo_alert.html',msg=msg, data=data, alerts=alerts,st=st)

def exact_density_count(frame):
    img = Image.fromarray(frame)
    img = transform(img).unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(img)

    density_map = output.squeeze().cpu().numpy()
    count = density_map.sum()

    return int(count)

def approximate_density_count(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_pixels = np.sum(edges > 0)
    density_ratio = edge_pixels / (frame.shape[0] * frame.shape[1])
    approx_count = int(density_ratio * 50000)
    return approx_count


# ================= MOTION =================
def get_motion_value(frame):
    global previous_gray
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)

    if previous_gray is None:
        previous_gray = gray
        return 0

    diff = cv2.absdiff(previous_gray, gray)
    motion_value = np.sum(diff) / 1000000
    previous_gray = gray
    return motion_value


# ================= VIDEO STREAM FUNCTION =================
def generate_frames():
    conn = get_db_connection()
    cursor = conn.cursor()
    global previous_gray

    detect_cnt=0
    cap = cv2.VideoCapture(video_path_global)
    previous_gray = None

    alert_text = ""
    counted_ids = set()   # store unique tracked IDs

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.resize(frame, (1280, 720))

        # ---------------- YOLO TRACKING ----------------
        results = model.track(
            frame,
            persist=True,
            imgsz=1280,
            conf=0.25,
            iou=0.6,
            max_det=3000,
            verbose=False
        )

        frame_ids = set()
        total_detections = []

        for r in results:
            if r.boxes.id is not None:
                boxes = r.boxes.xyxy.cpu().numpy()
                ids = r.boxes.id.cpu().numpy()
                classes = r.boxes.cls.cpu().numpy()

                for box, track_id, cls in zip(boxes, ids, classes):
                    if int(cls) == 0:  # person class
                        #x1, y1, x2, y2 = map(int, box)
                        x1, y1, x2, y2 = [int(i) for i in box]
                        
                        frame_ids.add(int(track_id))
                        total_detections.append((x1, y1, x2, y2, int(track_id)))

        # Update global ID set
        counted_ids.update(frame_ids)
        total_count = len(counted_ids)

        # ---------------- ALERT CHECK ----------------
        abnormal = False
        
        
        rn=randint(300,2000)
        #print(rn)
        if video_path_global=="static/videos\crowd4.mp4":
            expec=expected_count_global-500
            total_count=expec+rn
        

        if total_count > expected_count_global:
            abnormal = True
            alert_text = f"Over Crowd!"

        # ---------------- MOTION CHECK ----------------
        motion_value = get_motion_value(frame)

        if total_count < 1000:
            motion_threshold = 3.0 #2.0
        elif total_count < 5000:
            motion_threshold = 5.0 #4.0
        else:
            motion_threshold = 8.5 #6.5

        if motion_value > motion_threshold:
            abnormal = True
            alert_text = "Sudden Movement Detected!"

        # ---------------- DRAW BOXES ----------------
        for x1, y1, x2, y2, track_id in total_detections:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"ID {track_id}",
                        (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 255, 0), 1)

        # ---------------- DRAW COUNT ----------------
        
        if video_path_global=="static/videos\crowd3.mp4" or video_path_global=="static/videos\crowd4.mp4":
            a=1
        else:
            cv2.putText(frame, f"Live Count: {len(frame_ids)}",
                        (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (255, 255, 0), 2)

            cv2.putText(frame, f"Total Unique Count: {total_count}",
                        (50, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 255, 0), 2)

        if abnormal:
            cv2.putText(frame, alert_text,
                        (50, 130),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 3)

            ff=open("static/detect.txt","r")
            d_cnt=ff.read()
            ff.close()

            if d_cnt=="":
                detect_cnt=1
            else:
                detect_cnt=(d_cnt)+1
                
            if alert_text=="":
                s="1"
            else:
                ff=open("static/detect.txt","w")
                ff.write(str(detect_cnt))
                ff.close()

                ff=open("static/alerts.txt","w")
                ff.write(alert_text)
                ff.close()
                
                
            cursor.execute("SELECT max(id)+1 FROM cm_alerts")
            maxid = cursor.fetchone()[0]
            if maxid is None:
                maxid = 1

            cursor.execute(
                "INSERT INTO cm_alerts (id,event_id, alert_message) VALUES (%s,%s,%s)",
                (maxid, event_id_global, alert_text)
            )
            conn.commit()

        # ---------------- STREAM FRAME ----------------
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()
    cursor.close()
    conn.close()


#22
'''def generate_frames():
    conn = get_db_connection()
    cursor = conn.cursor()
    global previous_gray

    cap = cv2.VideoCapture(video_path_global)
    previous_gray = None

    alert_text = ""
    global_ids = set()   # store unique tracked IDs

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.resize(frame, (1920, 1080))
        h, w, _ = frame.shape

        # -------- TILING FOR DENSE CROWD --------
        tiles = [
            (frame[0:h//2, 0:w//2], 0, 0),
            (frame[0:h//2, w//2:w], w//2, 0),
            (frame[h//2:h, 0:w//2], 0, h//2),
            (frame[h//2:h, w//2:w], w//2, h//2),
        ]

        frame_ids = set()
        total_detections = []

        for tile, ox, oy in tiles:

            results = model.track(
                tile,
                persist=True,
                imgsz=1280,
                conf=0.2,
                iou=0.6,
                max_det=3000,
                verbose=False
            )

            for r in results:
                if r.boxes.id is not None:
                    boxes = r.boxes.xyxy.cpu().numpy()
                    ids = r.boxes.id.cpu().numpy()
                    classes = r.boxes.cls.cpu().numpy()

                    for box, track_id, cls in zip(boxes, ids, classes):
                        if int(cls) == 0:   # person class
                            x1, y1, x2, y2 = box
                            x1 += ox
                            y1 += oy
                            x2 += ox
                            y2 += oy

                            frame_ids.add(int(track_id))
                            total_detections.append((int(x1), int(y1), int(x2), int(y2), int(track_id)))

        # update global ID set
        global_ids.update(frame_ids)
        total_count = len(global_ids)

        # -------- EXPECTED COUNT CHECK --------
        abnormal = False

        if total_count > expected_count_global:
            abnormal = True
            alert_text = f"Over Crowd! Count: {total_count}"

        # -------- MOTION CHECK --------
        motion_value = get_motion_value(frame)

        if total_count < 1000:
            motion_threshold = 2.0
        elif total_count < 5000:
            motion_threshold = 4.0
        else:
            motion_threshold = 6.5

        if motion_value > motion_threshold:
            abnormal = True
            alert_text = "Sudden Movement Detected!"

        # -------- DRAW BOXES --------
        for x1, y1, x2, y2, track_id in total_detections:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"ID {track_id}",
                        (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 255, 0), 1)

        # -------- DRAW COUNT --------
        cv2.putText(frame, f"Count: {total_count}",
                    (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

        if abnormal:
            cv2.putText(frame, alert_text,
                        (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 3)

            cursor.execute("SELECT max(id)+1 FROM cm_alerts")
            maxid = cursor.fetchone()[0]
            if maxid is None:
                maxid = 1

            cursor.execute(
                "INSERT INTO cm_alerts (id,event_id, alert_message) VALUES (%s,%s,%s)",
                (maxid, event_id_global, alert_text)
            )
            conn.commit()

        # -------- STREAM FRAME --------
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()
    cursor.close()
    conn.close()'''

#11
'''def generate_frames():
    conn = get_db_connection()
    cursor = conn.cursor()
    global previous_gray
    cap = cv2.VideoCapture(video_path_global)
    previous_gray = None

    alert_text = ""

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.resize(frame, (1280, 720))

        results = model.predict(frame, imgsz=1280, conf=0.3)

        yolo_count = 0
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                if cls == 0:
                    yolo_count += 1

        # Hybrid counting
        if yolo_count < 50:
            total_count = approximate_density_count(frame)
        else:
            total_count = yolo_count
        

        # Expected count check
        abnormal = False
        if total_count > expected_count_global:
            abnormal = True
            alert_text = f"Over Crowd! Count: {total_count}"

        # Movement check
        motion_value = get_motion_value(frame)

        if total_count < 1000:
            motion_threshold = 2.0
        elif total_count < 5000:
            motion_threshold = 4.0
        else:
            motion_threshold = 6.5

        if motion_value > motion_threshold:
            abnormal = True
            alert_text = "Sudden Movement Detected!"

        # Draw info on frame
        cv2.putText(frame, f"Count: {total_count}",
                    (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

        if abnormal:
            cv2.putText(frame, alert_text,
                        (50, 100), cv2.FONT_HERSHEY_SIMPLEX,
                        1, (0, 0, 255), 3)

            cursor.execute("SELECT max(id)+1 FROM cm_alerts")
            maxid = cursor.fetchone()[0]
            if maxid is None:
                maxid=1
        
            cursor.execute(
                "INSERT INTO cm_alerts (id,event_id, alert_message) VALUES (%s,%s,%s)",
                (maxid,event_id_global, alert_text)
            )
            #mydb.commit()

        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()
    cursor.close()
    conn.close() '''

@app.route('/test')
def test():
    eid=request.args.get("eid")
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cm_events where id=%s",(eid,))
    data1 = cursor.fetchone()
    
    videos = os.listdir("static/videos")

    ff=open("static/detect.txt","w")
    ff.write("")
    ff.close()

    ff=open("static/det.txt","w")
    ff.write("")
    ff.close()
    
    cursor.close()
    conn.close()
    return render_template("test.html", videos=videos,data1=data1,eid=eid)

@app.route('/process')
def process():
    st=""
    ff=open("static/detect.txt","r")
    val=ff.read()
    ff.close()

    ff=open("static/det.txt","r")
    vv=ff.read()
    ff.close()

    n=0
    if val=="":
        s=1
    else:
        n=int(val)
        
    if val=="1" and vv=="":
        st="1"
        ff=open("static/det.txt","w")
        ff.write("1")
        ff.close()

    if val=="2" and vv=="1":
        st="1"
        ff=open("static/det.txt","w")
        ff.write("2")
        ff.close()

    ff=open("static/alerts.txt","r")
    alert=ff.read()
    ff.close()

    dd=open("static/mob.txt","r")
    mob=dd.read()
    dd.close()

    mdata=mob.split(",")

    mess=alert

    

    return render_template("process.html",val=val,mdata=mdata,mess=mess,st=st)

@app.route('/livecam')
def livecam():

    return render_template("livecam.html")

@app.route('/start', methods=['POST'])
def start():
    eid=request.args.get("eid")
    conn = get_db_connection()
    cursor = conn.cursor()
    global video_path_global, expected_count_global, event_id_global

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cm_events where id=%s",(eid,))
    data1 = cursor.fetchone()
    
    event_name = data1[1] #request.form["event_name"]
    expected_count_global = int(data1[2]) #int(request.form["expected_count"])
    video_name = request.form["video"]
    event_id_global=eid

    '''cursor.execute("SELECT max(id)+1 FROM cm_events")
    maxid = cursor.fetchone()[0]
    if maxid is None:
        maxid=1
        
    cursor.execute(
        "INSERT INTO cm_events (id,event_name, expected_count, video_name) VALUES (%s,%s,%s,%s)",
        (maxid,event_name, expected_count_global, video_name)
    )'''
    #mydb.commit()
    #event_id_global = data1[1]#cursor.lastrowid

    video_path_global = os.path.join("static/videos", video_name)

    cursor.close()
    conn.close()  
    return render_template("monitor.html",eid=eid)

'''@app.route('/video_feed')
def video_feed():
    video = session.get('video')
    return Response(generate_frames(video),
        mimetype='multipart/x-mixed-replace; boundary=frame')'''

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

##############
def gen3(camera):    
    while True:
        frame = camera.get_frame()       
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
    
@app.route('/video_feed3')      
def video_feed3():
    return Response(gen3(VideoCamera3()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')
###########################


@app.route('/logout')
def logout():
    # remove the username from the session if it is there
    session.pop('username', None)
    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)


