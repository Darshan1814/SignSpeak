import numpy as np
import math
import cv2
import os
import warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import pyttsx3
import tensorflow as tf
from keras.models import load_model
import mediapipe as mp
from PIL import Image, ImageTk, ImageSequence
from string import ascii_uppercase
import speech_recognition as sr
import enchant
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import googletrans
from googletrans import Translator
from gtts import gTTS
import threading
import datetime
import time

# Suppress TensorFlow warnings
tf.get_logger().setLevel('ERROR')

ddd = enchant.Dict("en-US")

class HandDetector:
    def __init__(self, maxHands=1):
        if hasattr(mp, 'solutions'):
            self.mp_hands = mp.solutions.hands
            self.mp_drawing = mp.solutions.drawing_utils
            self.hands = self.mp_hands.Hands(static_image_mode=False, max_num_hands=maxHands, min_detection_confidence=0.5)
        else:
            self.hands = None
    
    def findHands(self, img, draw=False, flipType=True):
        if not self.hands:
            return [], img
        
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.hands.process(imgRGB)
        allHands = []
        h, w, c = img.shape
        
        if results.multi_hand_landmarks:
            for handLms in results.multi_hand_landmarks:
                myHand = {}
                mylmList = []
                xList, yList = [], []
                
                for id, lm in enumerate(handLms.landmark):
                    px, py, pz = int(lm.x * w), int(lm.y * h), int(lm.z * w)
                    mylmList.append([px, py, pz])
                    xList.append(px)
                    yList.append(py)
                
                xmin, xmax = min(xList), max(xList)
                ymin, ymax = min(yList), max(yList)
                boxW, boxH = xmax - xmin, ymax - ymin
                bbox = xmin, ymin, boxW, boxH
                
                myHand['lmList'] = mylmList
                myHand['bbox'] = bbox
                allHands.append(myHand)
                
                if draw and self.mp_drawing:
                    self.mp_drawing.draw_landmarks(img, handLms, self.mp_hands.HAND_CONNECTIONS)
        
        return allHands, img

hd = HandDetector(maxHands=1)
hd2 = HandDetector(maxHands=1)

def playsound(path):
    os.system(f'afplay "{path}" &')

class SignSpeakApp:
    def __init__(self):
        self.vs = cv2.VideoCapture(0)
        self.current_image = None
        
        # Load model with compile=False to avoid warnings
        self.model = load_model('cnn8grps_rad1_model.h5', compile=False)
        self.model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        
        self.speak_engine = pyttsx3.init()
        self.speak_engine.setProperty("rate", 100)
        voices = self.speak_engine.getProperty("voices")
        if voices:
            self.speak_engine.setProperty("voice", voices[0].id)

        self.ct = {'blank': 0}
        for i in ascii_uppercase:
            self.ct[i] = 0
        
        self.str = " "
        self.current_symbol = ""
        self.word = " "
        self.word1 = self.word2 = self.word3 = self.word4 = " "
        self.prev_char = ""
        self.count = -1
        self.ten_prev_char = [" "] * 10
        self.offset = 29

        # Create modern UI
        self.root = tk.Tk()
        self.root.protocol('WM_DELETE_WINDOW', self.destructor)
        self.root.title("SignSpeak - Sign Language Translator")
        self.root.geometry("1600x900")
        self.root.configure(bg='#1a1a2e')
        
        self.setup_ui()
        self.video_loop()

    def setup_ui(self):
        # Modern color scheme
        bg_dark = '#1a1a2e'
        bg_card = '#16213e'
        accent = '#0f3460'
        primary = '#e94560'
        text = '#ffffff'
        button_bg = '#ffffff'  # White buttons
        button_text = '#000000'  # Black text
        button_hover = '#f0f0f0'  # Light gray on hover
        
        # Header
        header = tk.Frame(self.root, bg=accent, height=80)
        header.pack(fill='x')
        tk.Label(header, text="✋ SignSpeak", font=('Helvetica', 32, 'bold'), 
                bg=accent, fg=text).pack(side='left', padx=30, pady=15)
        tk.Label(header, text="Real-time Sign Language Translation", 
                font=('Helvetica', 14), bg=accent, fg='#aaa').pack(side='left', pady=15)
        
        # Main container
        main = tk.Frame(self.root, bg=bg_dark)
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left panel - Camera feeds
        left = tk.Frame(main, bg=bg_card, relief='flat', bd=0)
        left.pack(side='left', fill='both', expand=True, padx=(0,10))
        
        tk.Label(left, text="📹 Live Camera", font=('Helvetica', 16, 'bold'),
                bg=bg_card, fg=text).pack(pady=10)
        self.panel = tk.Label(left, bg='black')
        self.panel.pack(padx=15, pady=5)
        
        tk.Label(left, text="🖐️ Hand Detection", font=('Helvetica', 16, 'bold'),
                bg=bg_card, fg=text).pack(pady=10)
        self.panel2 = tk.Label(left, bg='black')
        self.panel2.pack(padx=15, pady=5)
        
        # Detection info
        info_frame = tk.Frame(left, bg=bg_card)
        info_frame.pack(pady=15)
        tk.Label(info_frame, text="Detected:", font=('Helvetica', 12),
                bg=bg_card, fg='#aaa').pack(side='left', padx=5)
        self.panel3 = tk.Label(info_frame, text="", font=('Helvetica', 24, 'bold'),
                               bg=bg_card, fg=primary, width=3)
        self.panel3.pack(side='left', padx=10)
        
        # Right panel - Translation & Controls
        right = tk.Frame(main, bg=bg_card, width=600)
        right.pack(side='right', fill='both', padx=(10,0))
        right.pack_propagate(False)
        
        # Translated text
        tk.Label(right, text="📝 Translated Text", font=('Helvetica', 16, 'bold'),
                bg=bg_card, fg=text).pack(pady=15)
        
        self.text_area = tk.Text(right, font=('Helvetica', 18), bg='#0f3460', fg=text,
                                relief='flat', wrap='word', height=6, insertbackground=text)
        self.text_area.pack(padx=20, fill='x')
        
        # Control buttons
        btn_frame = tk.Frame(right, bg=bg_card)
        btn_frame.pack(pady=15)
        
        speak_btn = tk.Button(btn_frame, text="🔊 Speak", font=('Helvetica', 12, 'bold'),
                 bg='#ffffff', fg='#000000', relief='solid', bd=1, padx=20, pady=10,
                 command=self.speak_fun, cursor='hand2', highlightthickness=0)
        speak_btn.pack(side='left', padx=5)
        
        clear_btn = tk.Button(btn_frame, text="🗑️ Clear", font=('Helvetica', 12, 'bold'),
                 bg='#ffffff', fg='#000000', relief='solid', bd=1, padx=20, pady=10,
                 command=self.clear_fun, cursor='hand2', highlightthickness=0)
        clear_btn.pack(side='left', padx=5)
        
        # Word suggestions
        tk.Label(right, text="💡 Suggestions", font=('Helvetica', 14, 'bold'),
                bg=bg_card, fg=text).pack(pady=10)
        
        sug_frame = tk.Frame(right, bg=bg_card)
        sug_frame.pack(pady=5)
        
        self.b1 = tk.Button(sug_frame, text="---", font=('Helvetica', 11, 'bold'), bg='#ffffff',
                           fg='#000000', relief='solid', bd=1, padx=15, pady=8, command=self.action1,
                           cursor='hand2', highlightthickness=0, width=12)
        self.b1.pack(side='left', padx=3)
        
        self.b2 = tk.Button(sug_frame, text="---", font=('Helvetica', 11, 'bold'), bg='#ffffff',
                           fg='#000000', relief='solid', bd=1, padx=15, pady=8, command=self.action2,
                           cursor='hand2', highlightthickness=0, width=12)
        self.b2.pack(side='left', padx=3)
        
        self.b3 = tk.Button(sug_frame, text="---", font=('Helvetica', 11, 'bold'), bg='#ffffff',
                           fg='#000000', relief='solid', bd=1, padx=15, pady=8, command=self.action3,
                           cursor='hand2', highlightthickness=0, width=12)
        self.b3.pack(side='left', padx=3)
        
        # Translation section
        tk.Label(right, text="🌐 Translation", font=('Helvetica', 14, 'bold'),
                bg=bg_card, fg=text).pack(pady=15)
        
        lang_frame = tk.Frame(right, bg=bg_card)
        lang_frame.pack()
        
        languages = list(googletrans.LANGUAGES.values())
        self.combo = ttk.Combobox(lang_frame, values=languages, font=('Helvetica', 11),
                                  state='readonly', width=15)
        self.combo.set("english")
        self.combo.pack(side='left', padx=5)
        
        trans_btn = tk.Button(lang_frame, text="Translate", font=('Helvetica', 11, 'bold'),
                 bg='#ffffff', fg='#000000', relief='solid', bd=1, padx=15, pady=8,
                 command=self.trans_text, cursor='hand2', highlightthickness=0)
        trans_btn.pack(side='left', padx=5)
        
        self.text_area2 = tk.Text(right, font=('Helvetica', 14), bg='#0f3460', fg=text,
                                 relief='flat', wrap='word', height=4, insertbackground=text)
        self.text_area2.pack(padx=20, pady=10, fill='x')
        
        speak_trans_btn = tk.Button(right, text="🔊 Speak Translation", font=('Helvetica', 11, 'bold'),
                 bg='#ffffff', fg='#000000', relief='solid', bd=1, padx=15, pady=8,
                 command=self.translatedtext, cursor='hand2', highlightthickness=0)
        speak_trans_btn.pack(pady=5)
        
        # Status bar
        self.panel5 = tk.Label(right, text="Ready to detect signs...", font=('Helvetica', 12),
                              bg=bg_card, fg='#aaa', wraplength=550, justify='left')
        self.panel5.pack(pady=15)

    def video_loop(self):
        try:
            ok, frame = self.vs.read()
            if ok and frame is not None:
                cv2image = cv2.flip(frame, 1)
                hands, _ = hd.findHands(cv2image, draw=False)
                
                cv2image_rgb = cv2.cvtColor(cv2image, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(cv2image_rgb)
                img_pil = img_pil.resize((480, 360))
                imgtk = ImageTk.PhotoImage(image=img_pil)
                self.panel.imgtk = imgtk
                self.panel.config(image=imgtk)
                
                if hands:
                    hand = hands[0]
                    x, y, w, h = hand['bbox']
                    
                    try:
                        image = cv2image[max(0, y-self.offset):y+h+self.offset, 
                                       max(0, x-self.offset):x+w+self.offset]
                        
                        if image.size > 0:
                            white = np.ones((400, 400, 3), dtype=np.uint8) * 255
                            handz, _ = hd2.findHands(image, draw=False)
                            
                            if handz:
                                self.pts = handz[0]['lmList']
                                
                                # Draw hand skeleton
                                os_x = ((400 - w) // 2) - 15
                                os_y = ((400 - h) // 2) - 15
                                
                                connections = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
                                             (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),
                                             (15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
                                
                                for start, end in connections:
                                    if start < len(self.pts) and end < len(self.pts):
                                        cv2.line(white, 
                                               (self.pts[start][0]+os_x, self.pts[start][1]+os_y),
                                               (self.pts[end][0]+os_x, self.pts[end][1]+os_y),
                                               (0, 200, 0), 3)
                                
                                for pt in self.pts:
                                    cv2.circle(white, (pt[0]+os_x, pt[1]+os_y), 4, (255, 0, 0), -1)
                                
                                self.predict(white)
                                
                                img2_pil = Image.fromarray(white)
                                img2_pil = img2_pil.resize((380, 285))
                                imgtk2 = ImageTk.PhotoImage(image=img2_pil)
                                self.panel2.imgtk = imgtk2
                                self.panel2.config(image=imgtk2)
                                
                                self.panel3.config(text=self.current_symbol)
                                
                                # Update suggestion buttons with visible text
                                self.b1.config(text=self.word1 if self.word1.strip() else "---")
                                self.b2.config(text=self.word2 if self.word2.strip() else "---")
                                self.b3.config(text=self.word3 if self.word3.strip() else "---")
                    except Exception as e:
                        pass
                
                self.panel5.config(text=f"Sentence: {self.str}")
        except Exception as e:
            pass
        finally:
            self.root.after(10, self.video_loop)

    def predict(self, test_image):
        white = test_image.reshape(1, 400, 400, 3) / 255.0
        prob = self.model.predict(white, verbose=0)[0]
        ch1 = np.argmax(prob)
        
        # Simplified prediction logic
        char_map = {0:'A', 1:'B', 2:'C', 3:'D', 4:'E', 5:'F', 6:'G', 7:'H',
                   8:'I', 9:'J', 10:'K', 11:'L', 12:'M', 13:'N', 14:'O', 15:'P',
                   16:'Q', 17:'R', 18:'S', 19:'T', 20:'U', 21:'V', 22:'W', 23:'X',
                   24:'Y', 25:'Z'}
        
        if ch1 in char_map:
            ch1 = char_map[ch1]
        else:
            ch1 = ''
        
        if ch1 and ch1 != self.prev_char:
            self.str += ch1
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, self.str)
        
        self.prev_char = ch1
        self.current_symbol = ch1
        self.count += 1
        self.ten_prev_char[self.count % 10] = ch1
        
        # Update suggestions
        if len(self.str.strip()) > 0:
            words = self.str.strip().split()
            if words:
                word = words[-1]
                self.word = word
                if len(word) > 1:
                    suggestions = ddd.suggest(word)
                    self.word1 = suggestions[0] if len(suggestions) > 0 else ""
                    self.word2 = suggestions[1] if len(suggestions) > 1 else ""
                    self.word3 = suggestions[2] if len(suggestions) > 2 else ""

    def action1(self):
        if self.word1:
            words = self.str.split()
            if words:
                words[-1] = self.word1
                self.str = ' '.join(words)
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, self.str)

    def action2(self):
        if self.word2:
            words = self.str.split()
            if words:
                words[-1] = self.word2
                self.str = ' '.join(words)
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, self.str)

    def action3(self):
        if self.word3:
            words = self.str.split()
            if words:
                words[-1] = self.word3
                self.str = ' '.join(words)
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, self.str)

    def speak_fun(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if text:
            threading.Thread(target=lambda: self.speak_engine.say(text) or self.speak_engine.runAndWait()).start()

    def clear_fun(self):
        self.str = " "
        self.text_area.delete(1.0, tk.END)
        self.word1 = self.word2 = self.word3 = ""

    def trans_text(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if text:
            try:
                translator = Translator()
                lang_code = next((k for k, v in googletrans.LANGUAGES.items() 
                                if v == self.combo.get().lower()), 'en')
                translated = translator.translate(text, dest=lang_code).text
                self.text_area2.delete(1.0, tk.END)
                self.text_area2.insert(tk.END, translated)
            except:
                messagebox.showerror("Error", "Translation failed")

    def translatedtext(self):
        text = self.text_area2.get(1.0, tk.END).strip()
        if text:
            try:
                lang_code = next((k for k, v in googletrans.LANGUAGES.items() 
                                if v == self.combo.get().lower()), 'en')
                tts = gTTS(text=text, lang=lang_code)
                tts.save("translated.mp3")
                time.sleep(0.5)
                playsound("translated.mp3")
            except:
                messagebox.showerror("Error", "Speech synthesis failed")

    def destructor(self):
        self.vs.release()
        cv2.destroyAllWindows()
        self.root.destroy()

if __name__ == "__main__":
    print("🚀 Starting SignSpeak...")
    app = SignSpeakApp()
    app.root.mainloop()
