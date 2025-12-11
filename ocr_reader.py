# OCR Text Reader - No NumPy/OpenCV Required
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk, ImageDraw
import pytesseract
import os

# ============ CONFIGURE TESSERACT PATH ============
# Update this path to match your Tesseract installation
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# ==================================================

class OCRReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR Text Reader v1.0")
        self.root.geometry("1200x700")
        
        # Check Tesseract installation
        self.check_tesseract()
        
        # Variables
        self.image = None
        self.original_image = None
        self.tk_image = None
        self.roi_coords = None
        self.drawing = False
        self.rect_start = None
        
        # Create GUI
        self.create_widgets()
        
        # Print success message
        print("=" * 50)
        print("OCR Reader Started Successfully!")
        print("Packages loaded: Pillow, PyTesseract")
        print("=" * 50)
    
    def check_tesseract(self):
        """Verify Tesseract is accessible"""
        try:
            version = pytesseract.get_tesseract_version()
            print(f"✅ Tesseract version: {version}")
        except Exception as e:
            error_msg = (
                "TESSERACT NOT FOUND!\n\n"
                "Please ensure:\n"
                "1. Tesseract OCR is installed\n"
                "2. Update line 11 in the code with correct path\n\n"
                "Common paths:\n"
                "• C:\\Program Files\\Tesseract-OCR\\tesseract.exe\n"
                "• C:\\Program Files (x86)\\Tesseract-OCR\\tesseract.exe\n\n"
                "Error details: " + str(e)
            )
            messagebox.showerror("Configuration Error", error_msg)
            self.root.after(100, self.root.destroy)  # Close app
    
    def create_widgets(self):
        # Configure dark theme colors
        BG_DARK = '#1a1a2e'
        BG_DARKER = '#16213e'
        BG_CANVAS = '#0f0f1e'
        TEXT_PRIMARY = '#e4e4e7'
        TEXT_SECONDARY = '#a1a1aa'
        ACCENT_PURPLE = '#8b5cf6'
        ACCENT_BLUE = '#3b82f6'
        ACCENT_PINK = '#ec4899'
        
        # Set window background
        self.root.configure(bg=BG_DARK)
        
        # Main container with dark theme
        main_frame = tk.Frame(self.root, bg=BG_DARK, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Image display
        left_frame = tk.LabelFrame(
            main_frame, 
            text="  🖼️  Image Preview  ",
            bg=BG_DARKER,
            fg=TEXT_PRIMARY,
            font=('Segoe UI', 11, 'bold'),
            relief=tk.FLAT,
            borderwidth=2,
            padx=10,
            pady=10
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Canvas with scrollbars
        canvas_container = tk.Frame(left_frame, bg=BG_DARKER)
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(
            canvas_container, 
            bg=BG_CANVAS,
            highlightthickness=2,
            highlightbackground=ACCENT_PURPLE,
            relief=tk.FLAT
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Custom scrollbars
        v_scroll = tk.Scrollbar(
            canvas_container,
            orient=tk.VERTICAL,
            command=self.canvas.yview,
            bg=BG_DARKER,
            troughcolor=BG_DARKER,
            activebackground=ACCENT_PURPLE
        )
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.configure(yscrollcommand=v_scroll.set)
        
        h_scroll = tk.Scrollbar(
            left_frame,
            orient=tk.HORIZONTAL,
            command=self.canvas.xview,
            bg=BG_DARKER,
            troughcolor=BG_DARKER,
            activebackground=ACCENT_PURPLE
        )
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.configure(xscrollcommand=h_scroll.set)
        
        # Bind mouse events for ROI
        self.canvas.bind("<ButtonPress-1>", self.start_roi)
        self.canvas.bind("<B1-Motion>", self.draw_roi)
        self.canvas.bind("<ButtonRelease-1>", self.end_roi)
        
        # Right panel - Controls and Text
        right_frame = tk.Frame(main_frame, bg=BG_DARK, width=480)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False)
        
        # Control buttons
        control_frame = tk.LabelFrame(
            right_frame,
            text="  ⚡ Controls  ",
            bg=BG_DARKER,
            fg=TEXT_PRIMARY,
            font=('Segoe UI', 11, 'bold'),
            relief=tk.FLAT,
            borderwidth=2,
            padx=12,
            pady=12
        )
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Create modern gradient-style buttons
        button_data = [
            ("📁  Load Image", self.load_image, "#667eea", "#764ba2"),
            ("🔍  Run OCR", self.run_ocr, "#f093fb", "#f5576c"),
            ("🗑️  Clear ROI", self.clear_roi, "#4facfe", "#00f2fe"),
            ("📋  Copy Text", self.copy_to_clipboard, "#43e97b", "#38f9d7"),
            ("🗑️  Clear All", self.clear_all, "#fa709a", "#fee140"),
        ]
        
        for text, command, color1, color2 in button_data:
            # Create button with modern styling
            btn = tk.Button(
                control_frame, 
                text=text, 
                command=command,
                bg=color1,
                fg='white',
                font=('Segoe UI', 10, 'bold'),
                relief=tk.FLAT,
                borderwidth=0,
                padx=20,
                pady=12,
                cursor='hand2',
                activebackground=color2,
                activeforeground='white'
            )
            btn.pack(fill=tk.X, pady=5)
            
            # Add hover effect simulation
            btn.bind('<Enter>', lambda e, b=btn, c=color2: b.config(bg=c))
            btn.bind('<Leave>', lambda e, b=btn, c=color1: b.config(bg=c))
        
        # Status area with gradient-like styling
        status_frame = tk.Frame(control_frame, bg=BG_DARKER)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = tk.Label(
            status_frame, 
            text="✅  Ready to read!", 
            bg='#10b981',
            fg='white',
            font=('Segoe UI', 9, 'bold'),
            padx=15,
            pady=8,
            relief=tk.FLAT
        )
        self.status_label.pack(fill=tk.X)
        
        self.roi_label = tk.Label(
            status_frame,
            text="🎯  ROI: Not selected",
            bg='#3b82f6',
            fg='white',
            font=('Segoe UI', 9),
            padx=15,
            pady=6,
            relief=tk.FLAT
        )
        self.roi_label.pack(fill=tk.X, pady=(8, 0))
        
        # Text display area with modern dark theme
        text_frame = tk.LabelFrame(
            right_frame,
            text="  📝  Extracted Text  ",
            bg=BG_DARKER,
            fg=TEXT_PRIMARY,
            font=('Segoe UI', 11, 'bold'),
            relief=tk.FLAT,
            borderwidth=2,
            padx=12,
            pady=12
        )
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        # Statistics bar with gradient
        stats_frame = tk.Frame(text_frame, bg='#6366f1', relief=tk.FLAT)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.stats_label = tk.Label(
            stats_frame,
            text="📊  Characters: 0  |  Words: 0  |  Lines: 0",
            bg='#6366f1',
            fg='white',
            font=('Segoe UI', 9, 'bold'),
            padx=10,
            pady=8
        )
        self.stats_label.pack()
        
        # Text display with dark code editor theme
        self.text_display = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#1e1e2e',
            fg='#e4e4e7',
            insertbackground='white',
            selectbackground='#6366f1',
            selectforeground='white',
            relief=tk.FLAT,
            borderwidth=2,
            highlightthickness=2,
            highlightbackground=ACCENT_PURPLE,
            height=18,
            width=48,
            padx=12,
            pady=12
        )
        self.text_display.pack(fill=tk.BOTH, expand=True)
    
    def load_image(self):
        """Load an image file"""
        file_path = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=[
                ("All images", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Open image
                self.original_image = Image.open(file_path)
                self.image = self.original_image.copy()
                self.roi_coords = None
                
                # Display image
                self.display_image()
                
                # Update status
                filename = os.path.basename(file_path)
                width, height = self.original_image.size
                self.status_label.config(
                    text=f"✅  Loaded: {filename} ({width}x{height})",
                    bg='#10b981'
                )
                self.roi_label.config(text="🎯  ROI: Not selected")
                
                # Clear previous text
                self.text_display.delete(1.0, tk.END)
                self.update_stats()
                
                print(f"Image loaded: {filename}")
                
            except Exception as e:
                messagebox.showerror("Load Error", f"Cannot load image:\n{str(e)}")
    
    def display_image(self):
        """Display image on canvas"""
        if self.image:
            # Clear canvas
            self.canvas.delete("all")
            
            # Convert to PhotoImage
            self.tk_image = ImageTk.PhotoImage(self.image)
            
            # Display on canvas
            self.image_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_image)
            
            # Update scroll region
            bbox = self.canvas.bbox(self.image_id)
            if bbox:
                self.canvas.config(scrollregion=bbox)
            
            # Keep reference
            self.canvas.image_ref = self.tk_image
    
    def start_roi(self, event):
        """Start drawing ROI rectangle"""
        if self.image:
            self.drawing = True
            self.rect_start = (event.x, event.y)
            
            # Create temporary rectangle
            self.temp_rect = self.canvas.create_rectangle(
                event.x, event.y, event.x, event.y,
                outline='red', width=2, dash=(5, 2),
                tags="temp_roi"
            )
    
    def draw_roi(self, event):
        """Update ROI rectangle while dragging"""
        if self.drawing and self.temp_rect:
            self.canvas.coords(
                self.temp_rect,
                self.rect_start[0], self.rect_start[1],
                event.x, event.y
            )
    
    def end_roi(self, event):
        """Finish drawing ROI"""
        if self.drawing:
            self.drawing = False
            
            # Get final coordinates
            x1, y1 = self.rect_start
            x2, y2 = event.x, event.y
            
            # Adjust for canvas scroll offset
            canvas_x = self.canvas.canvasx(0)
            canvas_y = self.canvas.canvasy(0)
            
            img_x1 = max(0, x1 - canvas_x)
            img_y1 = max(0, y1 - canvas_y)
            img_x2 = max(0, x2 - canvas_x)
            img_y2 = max(0, y2 - canvas_y)
            
            # Ensure x1 < x2 and y1 < y2
            if img_x1 > img_x2:
                img_x1, img_x2 = img_x2, img_x1
            if img_y1 > img_y2:
                img_y1, img_y2 = img_y2, img_y1
            
            # Remove temporary rectangle
            self.canvas.delete("temp_roi")
            
            # Check if ROI is large enough
            if (img_x2 - img_x1) > 20 and (img_y2 - img_y1) > 20:
                self.roi_coords = (img_x1, img_y1, img_x2, img_y2)
                self.draw_permanent_roi()
                
                width = img_x2 - img_x1
                height = img_y2 - img_y1
                self.roi_label.config(
                    text=f"🎯  ROI: {img_x1},{img_y1} to {img_x2},{img_y2} ({width}x{height})"
                )
                print(f"ROI set: {img_x1},{img_y1} to {img_x2},{img_y2}")
            else:
                self.roi_label.config(
                    text="⚠️  ROI: Selection too small - try again",
                    bg='#f59e0b'
                )
    
    def draw_permanent_roi(self):
        """Draw permanent ROI on image"""
        if self.roi_coords and self.original_image:
            # Create copy with ROI rectangle
            img_copy = self.original_image.copy()
            draw = ImageDraw.Draw(img_copy)
            x1, y1, x2, y2 = self.roi_coords
            draw.rectangle([x1, y1, x2, y2], outline='red', width=3)
            
            self.image = img_copy
            self.display_image()
    
    def clear_roi(self):
        """Clear ROI selection"""
        self.roi_coords = None
        if self.original_image:
            self.image = self.original_image.copy()
            self.display_image()
        self.roi_label.config(
            text="🎯  ROI: Not selected"
        )
        print("ROI cleared")
    
    def clear_all(self):
        """Clear everything"""
        self.image = None
        self.original_image = None
        self.tk_image = None
        self.roi_coords = None
        self.canvas.delete("all")
        self.text_display.delete(1.0, tk.END)
        self.status_label.config(
            text="✅  Ready to read!",
            bg='#10b981'
        )
        self.roi_label.config(
            text="🎯  ROI: Not selected"
        )
        self.update_stats()
        print("All cleared")
    
    def run_ocr(self):
        """Perform OCR on image"""
        if not self.original_image:
            messagebox.showwarning("No Image", "Please load an image first!")
            return
        
        self.status_label.config(
            text="⏳  Processing OCR...",
            bg='#f59e0b'
        )
        self.root.update()  # Update UI immediately
        
        try:
            # Get image region for OCR
            if self.roi_coords:
                x1, y1, x2, y2 = self.roi_coords
                ocr_image = self.original_image.crop((x1, y1, x2, y2))
                roi_info = f" (ROI: {x2-x1}x{y2-y1})"
            else:
                ocr_image = self.original_image
                roi_info = ""
            
            print(f"Running OCR{roi_info}...")
            
            # Perform OCR
            text = pytesseract.image_to_string(ocr_image)
            
            # Display extracted text
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(1.0, text)
            
            # Update statistics
            self.update_stats()
            
            # Create visual overlay
            self.create_text_overlay(ocr_image)
            
            self.status_label.config(
                text=f"✅  OCR Complete{roi_info}",
                bg='#10b981'
            )
            
            print(f"OCR complete{roi_info}")
            
        except Exception as e:
            self.status_label.config(
                text="❌  OCR Failed",
                bg='#ef4444'
            )
            messagebox.showerror("OCR Error", 
                f"OCR processing failed:\n\n{str(e)}\n\n"
                "Possible solutions:\n"
                "1. Check Tesseract installation\n"
                "2. Try a clearer image\n"
                "3. Ensure image contains text")
            print(f"OCR error: {e}")
    
    def create_text_overlay(self, image):
        """Create overlay showing detected text regions"""
        if not self.original_image:
            return
        
        try:
            # Get detailed OCR data
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Create overlay image
            if self.roi_coords:
                overlay = self.original_image.copy()
                offset_x, offset_y = self.roi_coords[0], self.roi_coords[1]
            else:
                overlay = self.original_image.copy()
                offset_x, offset_y = 0, 0
            
            draw = ImageDraw.Draw(overlay)
            
            # Draw bounding boxes for high-confidence detections
            n_boxes = len(ocr_data['level'])
            boxes_drawn = 0
            
            for i in range(n_boxes):
                confidence = int(ocr_data['conf'][i])
                if confidence > 60:  # Only high confidence
                    x = ocr_data['left'][i] + offset_x
                    y = ocr_data['top'][i] + offset_y
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    
                    # Draw green rectangle
                    draw.rectangle([x, y, x + w, y + h], outline='#4CAF50', width=1)
                    boxes_drawn += 1
            
            self.image = overlay
            self.display_image()
            
            if boxes_drawn > 0:
                print(f"Overlay: {boxes_drawn} text regions highlighted")
            
        except Exception as e:
            print(f"Note: Could not create overlay ({e})")
    
    def update_stats(self):
        """Update text statistics"""
        text = self.text_display.get(1.0, tk.END)
        char_count = len(text.replace('\n', '').replace(' ', ''))
        word_count = len(text.split())
        line_count = text.count('\n')
        
        self.stats_label.config(
            text=f"📊  Characters: {char_count:,}  |  Words: {word_count:,}  |  Lines: {line_count:,}"
        )
    
    def copy_to_clipboard(self):
        """Copy extracted text to clipboard"""
        text = self.text_display.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            
            # Show temporary confirmation
            self.status_label.config(
                text="✅  Text copied to clipboard!",
                bg='#10b981'
            )
            
            # Reset after 2 seconds
            self.root.after(2000, lambda: self.status_label.config(
                text="✅  Ready to read!",
                bg='#10b981'
            ))
            
            print("Text copied to clipboard")

def main():
    # Create main window
    root = tk.Tk()
    
    # Window configuration
    root.title("OCR Text Reader")
    root.geometry("1200x700")
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Create application
    app = OCRReaderApp(root)
    
    # Start main loop
    root.mainloop()

if __name__ == "__main__":
    main()