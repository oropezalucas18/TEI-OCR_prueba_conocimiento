from flask import Flask, request, render_template
import pytesseract
from PIL import Image
import os
import re

app = Flask(__name__)

# Ruta a Tesseract en Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_image(image_path):
    """Extrae texto de la imagen usando Tesseract"""
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img, lang='spa')
    return text

def clean_numbers(line):
    """Extrae y limpia números de una línea de texto"""
    raw_numbers = re.findall(r"\d+[.,]?\d*", line)
    cleaned = []
    for n in raw_numbers:
        try:
            cleaned.append(float(n.replace(",", ".")))
        except ValueError:
            continue
    return cleaned

def analyze_grades(text, tolerance=0.01):
    """Analiza un boletín línea por línea, validando promedios"""
    results = []
    for line in text.splitlines():
        numbers = clean_numbers(line)
        if len(numbers) >= 2:
            declared_avg = numbers[-1]
            grades = numbers[:-1]
            real_avg = sum(grades) / len(grades)
            is_ok = abs(real_avg - declared_avg) <= tolerance
            results.append({
                "line": line,
                "grades": grades,
                "declared_avg": declared_avg,
                "real_avg": round(real_avg, 2),
                "ok": is_ok
            })
    return results

@app.route("/", methods=["GET", "POST"])
def upload_file():
    if request.method == "POST":
        file = request.files["file"]
        if file:
            os.makedirs("uploads", exist_ok=True)
            filepath = os.path.join("uploads", file.filename)
            file.save(filepath)

            text = extract_text_from_image(filepath)
            grades_report = analyze_grades(text)

            return render_template("result.html",
                                   file=file.filename,
                                   text=text,
                                   grades_report=grades_report)
    return render_template("upload.html")

if __name__ == "__main__":
    app.run(debug=True)
