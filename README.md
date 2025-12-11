# 🔎 OCR Text Reader (GUI)

This is a simple, dependency-light Optical Character Recognition (OCR) desktop application built with Python's `tkinter` (GUI) and the `pytesseract` library. It allows users to load an image, select a specific Region of Interest (ROI), and extract text efficiently.

## ✨ Features

* **GUI Interface:** Modern dark theme built using `tkinter`.
* **Image Loading:** Supports common image formats (`.png`, `.jpg`, etc.).
* **Region of Interest (ROI) Selection:** Click and drag on the image canvas to select a specific area for focused OCR reading.
* **Text Extraction:** Uses the powerful Tesseract OCR engine via the `pytesseract` wrapper.
* **Visual Feedback:** Highlights detected text regions on the image preview after running OCR.
* **Utility:** Provides quick statistics (character/word count) and a one-click copy-to-clipboard function.

## ⚙️ Prerequisites

This application requires **Tesseract OCR** to be installed on your system, as it is a mandatory system dependency.

### 1. Install Tesseract OCR

Please follow the installation guide for your operating system:

* **Windows:** Download the installer from the [Tesseract GitHub/UB-Mannheim page](https://github.com/UB-Mannheim/tesseract/wiki).
* **macOS (using Homebrew):**
    ```bash
    brew install tesseract
    ```
* **Linux (Debian/Ubuntu):**
    ```bash
    sudo apt install tesseract-ocr
    ```

### 2. Note the Executable Path

You will need the exact path to the Tesseract executable file (`tesseract.exe` on Windows).

* **Common Windows Path:** `C:\Program Files\Tesseract-OCR\tesseract.exe`
* **Common Linux/macOS Path (if using a virtual environment):** `/usr/local/bin/tesseract` or `/usr/bin/tesseract`

## 🚀 Installation and Setup

Follow these steps to set up the Python environment and run the application.

### A. Create a Virtual Environment

It is highly recommended to use a virtual environment to isolate the project dependencies.

```bash
# 1. Create the virtual environment (named 'venv')
python -m venv venv

# 2. Activate the environment

# For Windows (Command Prompt/PowerShell):
.\venv\Scripts\activate

# For macOS or Linux (Bash/Zsh):
source venv/bin/activate
```

### B. Install Python Dependencies

The required Python packages are listed in `requirements.txt`.

```bash
pip install -r requirements.txt
```
(The required packages are `Pillow` and `pytesseract`)

### C. Configure Tesseract Path in Code

Open the main application script (e.g., `ocr_reader.py`) and update the `pytesseract.pytesseract.tesseract_cmd` variable (usually near the top) with the path you noted in the prerequisites.

Example for Windows:

```python
# ============ CONFIGURE TESSERACT PATH ============
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# ==================================================
```

### D. Run the Application

```bash
python ocr_reader.py
```