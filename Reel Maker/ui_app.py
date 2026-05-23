import PIL
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
from datetime import datetime
import os
import sys
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip

from PyQt5.QtGui import QImage, QPainter, QFont, QColor, QFontDatabase
from PyQt5.QtCore import Qt, QRect
from PyQt5.QtWidgets import QApplication

# Running a PyQt5 Application in the Background
qt_app = QApplication(sys.argv)

# Identifying the exact iskpota.TTF in your folder
font_id = QFontDatabase.addApplicationFont("iskpota.TTF")
if font_id != -1:
    font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
else:
    font_family = "Iskoola Pota"

ctk.set_appearance_mode("Dark")  
ctk.set_default_color_theme("blue")  

# The process of adding letters
def add_sinhala_text_to_image(image_path, text, output_path):
    img = QImage(image_path)
    img = img.convertToFormat(QImage.Format_RGB32) 
    
    painter = QPainter(img)
    painter.setRenderHint(QPainter.Antialiasing)
    
    font = QFont(font_family)
    font.setPixelSize(100) # Font size
    painter.setFont(font)
    painter.setPen(QColor("white")) 
    
    y_position = 40 # Y position
    
    text_rect = QRect(20, y_position, img.width() - 40, img.height() - y_position)
    
    # Wrapping and centering the text
    painter.drawText(text_rect, Qt.AlignHCenter | Qt.TextWordWrap, text)
    painter.end()
    
    img.save(output_path, "JPEG")

# The process of creating a video
def create_video_process(video_path, image_path, sinhala_text, status_label):
    try:
        status_label.configure(text="Status: Processing image...", text_color="yellow")
        
        temp_img_path = "temp_with_text.jpg"
        output_folder = "Output_Reels"
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        # The process of adding letters to the image
        add_sinhala_text_to_image(image_path, sinhala_text, temp_img_path)
        
        status_label.configure(text="Status: Processing image... (Please wait a moment)")
        
        video = VideoFileClip(video_path)
        img_clip = ImageClip(temp_img_path).set_duration(video.duration)
        
        img_clip = img_clip.resize(width=video.w)
        img_clip = img_clip.set_position(("center", "bottom"))

        final_video = CompositeVideoClip([video, img_clip], size=video.size)

        time_stamp = datetime.now().strftime("%H%M%S")
        output_name = f"{sinhala_text}_{time_stamp}.mp4"
        final_output_path = os.path.join(output_folder, output_name)

        final_video.write_videofile(final_output_path, fps=24, logger=None)
        
        video.close()
        img_clip.close()
        final_video.close()
        
        if os.path.exists(temp_img_path):
            os.remove(temp_img_path)
            
        status_label.configure(text=f"Success! The video '{output_folder}' is in the folder.", text_color="green")
        messagebox.showinfo("Success!", "Video created successfully!")
        
    except Exception as e:
        status_label.configure(text=f"An error occurred: {str(e)}", text_color="red")
        messagebox.showerror("Error", f"An error occurred while creating the video.:\n{str(e)}")

# UI (User Interface) Design
class ReelApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Reel Creator Pro")
        self.geometry("500x500")

        self.video_path = None
        self.image_path = None

        self.title_label = ctk.CTkLabel(self, text="Reel Creater Pro", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(pady=20)

        self.btn_video = ctk.CTkButton(self, text="Select the video", command=self.select_video)
        self.btn_video.pack(pady=10)
        self.lbl_video = ctk.CTkLabel(self, text="No video selected")
        self.lbl_video.pack()

        self.btn_image = ctk.CTkButton(self, text="Select the template image", command=self.select_image)
        self.btn_image.pack(pady=10)
        self.lbl_image = ctk.CTkLabel(self, text="No template image selected")
        self.lbl_image.pack()

        self.text_input = ctk.CTkEntry(self, placeholder_text="Enter the text here", width=300)
        self.text_input.pack(pady=20)

        self.btn_create = ctk.CTkButton(self, text="Create Video", command=self.start_creation, fg_color="green", hover_color="darkgreen")
        self.btn_create.pack(pady=20)

        self.lbl_status = ctk.CTkLabel(self, text="Status: Ready", font=ctk.CTkFont(size=14))
        self.lbl_status.pack(pady=10)

    def select_video(self):
        self.video_path = filedialog.askopenfilename(title="Select the video", filetypes=[("Video Files", "*.mp4 *.mov *.avi")])
        if self.video_path:
            self.lbl_video.configure(text=f"...{self.video_path[-25:]}")

    def select_image(self):
        self.image_path = filedialog.askopenfilename(title="Select the template image", filetypes=[("Image Files", "*.jpg *.png *.jpeg")])
        if self.image_path:
            self.lbl_image.configure(text=f"...{self.image_path[-25:]}")

    def start_creation(self):
        text = self.text_input.get()
        if not self.video_path or not self.image_path or not text:
            messagebox.showwarning("Warning", "Please fill in all the details.")
            return

        self.btn_create.configure(state="disabled") 
        threading.Thread(target=self.run_process, args=(self.video_path, self.image_path, text)).start()

    def run_process(self, video_path, image_path, text):
        create_video_process(video_path, image_path, text, self.lbl_status)
        self.btn_create.configure(state="normal") 

if __name__ == "__main__":
    app = ReelApp()
    app.mainloop()