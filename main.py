
import base64
import os
import cv2
import numpy as np
import tensorflow as tf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from math import factorial

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
# class names from training notebook
class_names = ['!',
                '(',
                ')',
                '+',
                '-',
                '0',
                '1',
                '2',
                '3',
                '4',
                '5',
                '6',
                '7',
                '8',
                '9',
                'div',
                'times']

@app.on_event("startup")
def load_model():
    global model
    model = tf.keras.models.load_model('new_model.keras')

class ImageData(BaseModel):
    image: str # base64 encoded image

def getOverlap(a, b):
     return max(0, min(a[1], b[1]) - max(a[0], b[0]))

def detect_contours(img):
    input_image_cpy = img.copy()
    binarized = cv2.adaptiveThreshold(input_image_cpy,255,cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY,11,2)
    inverted_binary_img = ~binarized
    contours_list, hierarchy = cv2.findContours(inverted_binary_img, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    l = []
    for c in contours_list:
        x, y, w, h = cv2.boundingRect(c)
        l.append([x, y, w, h])
        
    lcopy = l.copy()
    keep = []
    while len(lcopy) != 0:
        curr_x, curr_y, curr_w, curr_h = lcopy.pop(0)
        if curr_w * curr_h < 20:
            continue
        throw = []
        for i, (x, y, w, h) in enumerate(lcopy):
            curr_interval = [curr_x, curr_x+curr_w]
            next_interval = [x, x+w]
            if getOverlap(curr_interval, next_interval) > 1 :
                new_interval_x = [min(curr_x, x), max(curr_x+curr_w, x+w)]
                new_interval_y = [min(curr_y, y), max(curr_y+curr_h, y+h)]
                newx, neww = new_interval_x[0], new_interval_x[1] - new_interval_x[0]
                newy, newh = new_interval_y[0], new_interval_y[1] - new_interval_y[0]
                curr_x, curr_y, curr_w, curr_h = newx, newy, neww, newh
                throw.append(i)
        for ind in sorted(throw, reverse=True):
            lcopy.pop(ind)
        keep.append([curr_x, curr_y, curr_w, curr_h])
    
    return keep

def resize_pad(img, size, padColor=255):
    h, w = img.shape[:2]
    sh, sw = size
    if h > sh or w > sw:
        interp = cv2.INTER_AREA
    else:
        interp = cv2.INTER_CUBIC
    aspect = w/h
    if aspect > 1:
        new_w = sw
        new_h = int(np.round(new_w/aspect))
        pad_vert = (sh-new_h)/2
        pad_top, pad_bot = int(np.floor(pad_vert)), int(np.ceil(pad_vert))
        pad_left, pad_right = 0, 0
    elif aspect < 1:
        new_h = sh
        new_w = int(np.round(new_h*aspect))
        pad_horz = (sw-new_w)/2
        pad_left, pad_right = int(np.floor(pad_horz)), int(np.ceil(pad_horz))
        pad_top, pad_bot = 0, 0
    else:
        new_h, new_w = sh, sw
        pad_left, pad_right, pad_top, pad_bot = 0, 0, 0, 0

    if len(img.shape) == 3 and not isinstance(padColor, (list, tuple, np.ndarray)):
        padColor = [padColor]*3

    scaled_img = cv2.resize(img, (new_w, new_h), interpolation=interp)
    scaled_img = cv2.copyMakeBorder(scaled_img, pad_top, pad_bot, pad_left, pad_right, borderType=cv2.BORDER_CONSTANT, value=padColor)
    return scaled_img

def preprocess(img):
    binarized = np.expand_dims(cv2.adaptiveThreshold(img,255,cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY,11,2), -1)
    inverted_binary_img = ~binarized
    return inverted_binary_img

@app.post("/predict")
def predict_equation(data: ImageData):
    try:
        if ',' in data.image:
            image_data = base64.b64decode(data.image.split(',')[1])
        else:
            image_data = base64.b64decode(data.image)
        
        np_arr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_GRAYSCALE)
        
        # Add white padding to avoid edge cutoff
        img = cv2.copyMakeBorder(img, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
        
        keep_boxes = detect_contours(img)
        keep_boxes.sort(key=lambda b: b[0])
        
        equation_str = ""
        print_str = ""
        
        for (x, y, w, h) in keep_boxes:
            crop = img[y:y+h, x:x+w]
            padded_img = resize_pad(crop, (45, 45), padColor=255)
            preprocessed_crop = preprocess(padded_img)
            batch = np.expand_dims(preprocessed_crop, axis=0) 
            
            prediction = model.predict(batch, verbose=0)
            predicted_class_index = np.argmax(prediction[0])
            predicted_class = class_names[predicted_class_index]
            print_str += predicted_class

            if predicted_class == '!':
                num_str = ""
                paren_count = 0
                
                # Backtrack through the string safely
                while len(equation_str) > 0:
                    last_char = equation_str[-1]
                    
                    if last_char == ')':
                        # We hit a closing parenthesis, track it and remove it
                        paren_count += 1
                        equation_str = equation_str[:-1]
                    elif last_char.isdigit():
                        # Extract the digit
                        num_str = last_char + num_str
                        equation_str = equation_str[:-1]
                    elif last_char == '(' and paren_count > 0:
                        # We hit a matching opening parenthesis, remove it
                        paren_count -= 1
                        equation_str = equation_str[:-1]
                        # If we've closed the block we were looking at, stop backtracking
                        if paren_count == 0:
                            break
                    else:
                        # Stop if we hit a math operator (+, -) or an unmatched (
                        break
                
                if num_str:
                    fact_result = factorial(int(num_str))
                    equation_str += str(fact_result)
                
                continue    
            
            equation_str += predicted_class
        
        print_str = print_str.replace('times', '*').replace('div', '/')
        
        
        parsed_str = equation_str.replace('times', '*').replace('div', '/')
        
        
        try:
            result = str(eval(parsed_str))
        except Exception:
            result = "Error"
            
        return {"equation": print_str, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_index():
    return FileResponse("index.html")

app.mount("/", StaticFiles(directory="."), name="static")
\n