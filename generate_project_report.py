"""
DigitVision AI - Official Academic Project Report Generator
Strictly follows the uploaded Chandigarh University format,
uses simple human-written language, and embeds LIGHT-MODE ONLY figures.
Outputs: DigitVision_AI_Project_Report.docx
"""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
CU_LOGO_PATH = RESULTS_DIR / "cu_logo_extracted.png"
if not CU_LOGO_PATH.exists():
    CU_LOGO_PATH = RESULTS_DIR / "cu_logo.png"

doc = Document()

# Standard 1-inch margins
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)


# ------------------------------------------------------------------------------
# Simple Formatting Helpers (Clean Academic Typography)
# ------------------------------------------------------------------------------
def set_font(run, name="Times New Roman", size=10.5, bold=False, italic=False, color=RGBColor(0, 0, 0)):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_heading_1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, name="Times New Roman", size=13.5, bold=True, color=RGBColor(163, 0, 0))
    return p


def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, name="Times New Roman", size=11.5, bold=True, color=RGBColor(30, 41, 59))
    return p


def add_body_paragraph(text, space_after=5, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    set_font(run, name="Times New Roman", size=10.5, italic=italic)
    return p


def add_bullet(bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.space_after = Pt(3)
    run_b = p.add_run(bold_prefix)
    set_font(run_b, name="Times New Roman", size=10.0, bold=True)
    run_t = p.add_run(text)
    set_font(run_t, name="Times New Roman", size=10.0)
    return p


def add_image_with_caption(img_path, caption_text, width_inches=5.5):
    path_obj = Path(img_path)
    if not path_obj.exists():
        print(f"Warning: Image {img_path} not found.")
        return
    p_img = doc.add_paragraph()
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_img = p_img.add_run()
    run_img.add_picture(str(path_obj), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(1)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap = p_cap.add_run(caption_text)
    set_font(run_cap, name="Times New Roman", size=9.5, bold=True, italic=True, color=RGBColor(71, 85, 105))


def style_table(table, col_widths, headers, data):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    hdr_cells = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = h_text
        hdr_cells[i].width = col_widths[i]
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        set_font(p.runs[0], name="Times New Roman", size=9.5, bold=True, color=RGBColor(255, 255, 255))
        shading = parse_xml(r'<w:shd {} w:fill="A30000"/>'.format(nsdecls('w')))
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)

    for r_idx, row_data in enumerate(data):
        row_cells = table.rows[r_idx + 1].cells
        bg_hex = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            row_cells[c_idx].width = col_widths[c_idx]
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if c_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(p.runs[0], name="Times New Roman", size=9.0, color=RGBColor(15, 23, 42))
            shading = parse_xml(r'<w:shd {} w:fill="{}"/>'.format(nsdecls('w'), bg_hex))
            row_cells[c_idx]._tc.get_or_add_tcPr().append(shading)


# ==============================================================================
# COVER PAGE (Matches Uploaded CU Format)
# ==============================================================================
if CU_LOGO_PATH.exists():
    p_logo = doc.add_paragraph()
    p_logo.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_after = Pt(16)
    p_logo.add_run().add_picture(str(CU_LOGO_PATH), width=Inches(4.2))

p_rep = doc.add_paragraph()
p_rep.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_rep.paragraph_format.space_before = Pt(10)
p_rep.paragraph_format.space_after = Pt(4)
r = p_rep.add_run("A PROJECT REPORT\nON")
set_font(r, name="Times New Roman", size=14, bold=True, color=RGBColor(15, 23, 42))

p_proj_title = doc.add_paragraph()
p_proj_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_proj_title.paragraph_format.space_before = Pt(8)
p_proj_title.paragraph_format.space_after = Pt(28)
r_title = p_proj_title.add_run("“DIGITVISION AI: HANDWRITTEN ALPHANUMERIC RECOGNITION & BANK CHEQUE SCANNER”")
set_font(r_title, name="Times New Roman", size=15.0, bold=True, color=RGBColor(163, 0, 0))

# Submitted by / Submitted to
sub_table = doc.add_table(rows=5, cols=2)
sub_table.alignment = WD_TABLE_ALIGNMENT.CENTER
sub_widths = [Inches(3.4), Inches(3.4)]

headers_sub = ["Submitted by:", "Submitted to:"]
for i, h in enumerate(headers_sub):
    cell = sub_table.cell(0, i)
    cell.width = sub_widths[i]
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(h)
    set_font(r, name="Times New Roman", size=10.5, bold=True, color=RGBColor(15, 23, 42))

students = [
    "1. [Student Name 1] (UID: [2XBCSXXXX])",
    "2. [Student Name 2] (UID: [2XBCSXXXX])",
    "3. [Student Name 3] (UID: [2XBCSXXXX])",
    "4. [Student Name 4] (UID: [2XBCSXXXX])"
]
faculty = [
    "[Name of Faculty]",
    "Assistant Professor / Associate Professor",
    "Department of Computer Science & Engineering",
    "Ecode: [E-XXXXX]"
]

for idx in range(4):
    cell_s = sub_table.cell(idx + 1, 0)
    cell_s.width = sub_widths[0]
    p_s = cell_s.paragraphs[0]
    p_s.paragraph_format.space_after = Pt(2)
    r_s = p_s.add_run(students[idx])
    set_font(r_s, name="Times New Roman", size=9.5)

    cell_f = sub_table.cell(idx + 1, 1)
    cell_f.width = sub_widths[1]
    p_f = cell_f.paragraphs[0]
    p_f.paragraph_format.space_after = Pt(2)
    r_f = p_f.add_run(faculty[idx])
    set_font(r_f, name="Times New Roman", size=9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(24)
p_foot = doc.add_paragraph()
p_foot.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_f1 = p_foot.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\nCHANDIGARH UNIVERSITY, GHARUAN, MOHALI\nACADEMIC YEAR 2026")
set_font(r_f1, name="Times New Roman", size=10, bold=True, color=RGBColor(51, 65, 85))

doc.add_page_break()


# ==============================================================================
# ACKNOWLEDGEMENT
# ==============================================================================
add_heading_1("ACKNOWLEDGEMENT")

add_body_paragraph(
    "We would like to express our sincere thanks to our project guide, [Name of Faculty], Department of Computer Science and "
    "Engineering, Chandigarh University, for guiding us throughout this project. Their regular suggestions and practical feedback "
    "helped us improve our project from a simple digit recognition app into a real-world alphanumeric recognition and bank cheque "
    "scanning tool."
)

add_body_paragraph(
    "We are also thankful to our project evaluators for suggesting that we expand our model to read letters as well as numbers using "
    "the EMNIST dataset, and build a bank cheque scanner where users can upload cheque images for automated checking. That feedback "
    "made our project much more useful and practical."
)

add_body_paragraph(
    "Finally, we thank the Head of Department and Chandigarh University for giving us good lab facilities and a supportive "
    "learning environment, along with our friends and family for their encouragement."
)

add_body_paragraph(
    "Team Members:\n"
    "1. [Student Name 1] (UID: [2XBCSXXXX])\n"
    "2. [Student Name 2] (UID: [2XBCSXXXX])\n"
    "3. [Student Name 3] (UID: [2XBCSXXXX])\n"
    "4. [Student Name 4] (UID: [2XBCSXXXX])"
)

doc.add_page_break()


# ==============================================================================
# TABLE OF CONTENTS (Matches Uploaded Format Titles Exactly)
# ==============================================================================
add_heading_1("TABLE OF CONTENTS")

toc_items = [
    ("1. INTRODUCTION", "1"),
    ("2. REQUIREMENTS", "2"),
    ("3. METHODOLOGY", "3"),
    ("4. RESULTS AND DISCUSSION", "6"),
    ("5. SOURCES OF ERRORS", "9"),
    ("6. APPLICATIONS", "10"),
    ("7. OUTCOMES OF PROJECT", "11"),
]

for title, page in toc_items:
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.line_spacing = 1.25
    p_toc.paragraph_format.space_after = Pt(4)
    r_t = p_toc.add_run(title)
    set_font(r_t, name="Times New Roman", size=11, bold=True)
    r_dots = p_toc.add_run(" " + "." * max(10, 68 - len(title)) + " ")
    set_font(r_dots, name="Times New Roman", size=10, color=RGBColor(148, 163, 184))
    r_p = p_toc.add_run(page)
    set_font(r_p, name="Times New Roman", size=11, bold=True)

doc.add_page_break()


# ==============================================================================
# 1. INTRODUCTION
# ==============================================================================
add_heading_1("1. INTRODUCTION")

add_body_paragraph(
    "Reading handwritten text automatically is a very useful problem in computer vision and artificial intelligence. In our daily life, "
    "we see handwritten numbers and letters on bank cheques, postal parcels, admission forms, and exam answer sheets. Humans can read "
    "different handwriting styles quite easily, even if the writing is slightly tilted, large, or small. However, normal computer programs "
    "fail because everyone writes differently."
)

add_body_paragraph(
    "We built DigitVision AI to solve this problem using Deep Learning. First, we started with a web application where a user can draw "
    "any digit from 0 to 9 on the screen, and our trained AI model predicts the number immediately along with a confidence percentage. "
    "Later, based on evaluator feedback to connect this AI model to a real-world use case, we expanded our project in two major ways:"
)

add_bullet("1. Alphanumeric Recognition (EMNIST): ", "We trained a second AI model on the EMNIST dataset so the system can now read not only digits (0 to 9), but also English letters (A to Z and common lowercase letters).")
add_bullet("2. Bank Cheque Scanner with Upload Option: ", "We added a complete Bank Cheque Scanner page where users can either test sample cheques (SBI, HDFC, ICICI) or upload their own cheque photo. The system automatically finds and reads the Amount, Date, Payee Name, Account Number, and Cheque Number.")

add_body_paragraph(
    "Our goal is to keep the entire workflow simple, fast, and easy to use for anyone through a normal web browser."
)

doc.add_page_break()


# ==============================================================================
# 2. REQUIREMENTS
# ==============================================================================
add_heading_1("2. REQUIREMENTS")

add_heading_2("2.1 Software & Tools Used")
add_bullet("• Python (3.14): ", "The main programming language used to write the backend server and train the AI models.")
add_bullet("• TensorFlow / Keras: ", "Used to build, train, and save our Convolutional Neural Network (CNN) models for digits and letters.")
add_bullet("• Flask: ", "A lightweight Python web framework that connects our webpage buttons and canvas to our AI model.")
add_bullet("• OpenCV & Pillow (PIL): ", "Image libraries used to crop cheque borders, remove printed guidelines, and resize drawings to 28x28 pixels.")
add_bullet("• Windows OCR (winocr): ", "Helps locate words and printed labels accurately on real uploaded cheque photos.")
add_bullet("• HTML, CSS & JavaScript: ", "Used to build the drawing box, cheque upload page, and clean result cards in the web browser.")

add_heading_2("2.2 Hardware Used")
add_bullet("• Processor: ", "Standard multi-core laptop CPU (Intel Core i5 / i7 or AMD Ryzen 5 / 7).")
add_bullet("• RAM: ", "Minimum 8 GB RAM (needed smoothly when training on over 1 lakh character images).")
add_bullet("• Storage: ", "Around 2 to 3 GB free disk space for Python packages, MNIST/EMNIST datasets, and saved model files.")

p_tbl1 = doc.add_paragraph()
p_tbl1.paragraph_format.space_before = Pt(6)
p_tbl1.paragraph_format.space_after = Pt(3)
r_tt1 = p_tbl1.add_run("Table 1: Main Software & Tools Summary")
set_font(r_tt1, name="Times New Roman", size=10, bold=True, italic=True)

tbl1 = doc.add_table(rows=6, cols=3)
tbl1_w = [Inches(1.8), Inches(2.0), Inches(3.0)]
tbl1_h = ["Area", "Tool / Library", "Why We Used It"]
tbl1_d = [
    ["AI Model Training", "TensorFlow / Keras", "Train neural networks on MNIST (digits) and EMNIST (letters)"],
    ["Web Server", "Flask (Python)", "Receive uploaded images and send AI predictions back"],
    ["Image Cleaning", "OpenCV & Pillow", "Remove borders, clean lines, and resize images to 28x28"],
    ["Document OCR", "winocr", "Find exact positions of Payee, Date, and Amount on cheques"],
    ["User Interface", "HTML, CSS, JS", "Drawing canvas, sample buttons, and file upload option"]
]
style_table(tbl1, tbl1_w, tbl1_h, tbl1_d)

doc.add_page_break()


# ==============================================================================
# 3. METHODOLOGY
# ==============================================================================
add_heading_1("3. METHODOLOGY")

add_body_paragraph(
    "To make DigitVision AI accurate and reliable, we divided the working process into simple, clear stages as shown in Figure 1."
)

add_image_with_caption(
    RESULTS_DIR / "light_architecture.png",
    "Figure 1: Step-by-Step Working Flow of DigitVision AI",
    width_inches=5.8
)

add_heading_2("3.1 Training Two AI Models (Digits & Alphanumeric)")
add_body_paragraph(
    "We trained two separate Convolutional Neural Network (CNN) models depending on what needs to be recognized:"
)
add_bullet("1. Digit Model (MNIST Dataset): ", "Trained on 60,000 handwritten digit images (0 to 9). Because it only has 10 choices, it gives very high accuracy (99.01%) on numerical fields like Cheque Amount, Date, and Account Number.")
add_bullet("2. Alphanumeric Model (EMNIST Balanced Dataset): ", "Trained on 1,12,800 images covering 47 classes (digits 0-9, capital letters A-Z, and distinct small letters like a, b, d, e, f, g, h, n, q, r, t). This model is used for reading names on cheques and recognizing letters drawn on the canvas.")

add_body_paragraph(
    "During EMNIST data loading, we noticed that raw EMNIST images come rotated sideways and flipped. So we corrected every image "
    "orientation using a simple transpose step before training so that letters stand upright just like normal handwriting."
)

p_tbl2 = doc.add_paragraph()
p_tbl2.paragraph_format.space_before = Pt(6)
p_tbl2.paragraph_format.space_after = Pt(3)
r_tt2 = p_tbl2.add_run("Table 2: Comparison Between Our Two Trained Models")
set_font(r_tt2, name="Times New Roman", size=10, bold=True, italic=True)

tbl2 = doc.add_table(rows=5, cols=3)
tbl2_w = [Inches(2.0), Inches(2.4), Inches(2.4)]
tbl2_h = ["Feature", "Digit Model (MNIST)", "Alphanumeric Model (EMNIST)"]
tbl2_d = [
    ["Characters Supported", "10 Digits (0 to 9)", "47 Classes (0-9, A-Z, a-t)"],
    ["Training Images", "60,000 images", "1,12,800 images"],
    ["Test Images Checked", "10,000 unseen images", "18,800 unseen images"],
    ["Final Accuracy", "99.01%", "87.91%"]
]
style_table(tbl2, tbl2_w, tbl2_h, tbl2_d)

add_heading_2("3.2 Cleaning & Preparing Drawings (5-Step Preprocessing)")
add_body_paragraph(
    "When someone draws on a screen or when we cut a single character from a bank cheque, the image size is big and may have empty "
    "space around it. Our AI models strictly expect clean 28x28 pixel images. As shown in Figure 2, every image goes through five steps "
    "before prediction: removing background noise, tightly cropping around the ink, resizing inside a 20x20 box while keeping its shape, "
    "placing it at the center of a 28x28 box, and converting pixel values between 0 and 1."
)

add_image_with_caption(
    RESULTS_DIR / "light_preprocessing.png",
    "Figure 2: Five Simple Steps Used to Clean Every Character Image",
    width_inches=5.8
)

add_heading_2("3.3 How the Bank Cheque Scanner Works")
add_body_paragraph(
    "Reading a real bank cheque is much harder than reading a single drawing on a blank canvas because cheques contain printed box "
    "lines, underlines, bank logos, and labels like 'Rs.' or 'PAY'. When a user uploads a cheque image, our scanner performs these steps:"
)
add_bullet("• Step 1 (Auto Crop Outer Margins): ", "If the uploaded photo has black borders or empty space around the cheque paper, the scanner finds the main cheque rectangle and crops out the extra borders.")
add_bullet("• Step 2 (Find Fields & Ignore Printed Labels): ", "It looks for key sections on the cheque — Amount in Figures, Date, Payee Name, Account Number, and the 6-digit MICR Cheque Number — and ignores printed symbols like 'Rs.' or '₹' so they are not mistaken for digits.")
add_bullet("• Step 3 (Cut Characters & Predict): ", "Each field is broken down into individual characters. Each character is passed to our AI model to get its prediction and confidence score.")
add_bullet("• Step 4 (Check Banking Rules): ", "Finally, the system checks basic CTS-2010 banking rules: whether the date looks valid, whether the amount is a clean number, and whether a 6-digit cheque serial number is present.")

add_image_with_caption(
    RESULTS_DIR / "light_ui_work.png",
    "Figure 3: Light-Mode Overview of Drawing App and Bank Cheque Scanner Output",
    width_inches=5.8
)

doc.add_page_break()


# ==============================================================================
# 4. RESULTS AND DISCUSSION
# ==============================================================================
add_heading_1("4. RESULTS AND DISCUSSION")

add_heading_2("4.1 Digit Model Results (MNIST)")
add_body_paragraph(
    "When tested on 10,000 unseen handwritten digit images, the MNIST digit model correctly identified 9,901 digits, giving an "
    "overall accuracy of 99.01%. As shown in Figure 4 and Figure 5, the training and validation curves go up smoothly together, meaning "
    "the model learned well without just memorizing the training pictures."
)

add_image_with_caption(
    RESULTS_DIR / "training_history.png",
    "Figure 4: MNIST Digit Model Training Accuracy and Error Loss Curves",
    width_inches=5.6
)

add_image_with_caption(
    RESULTS_DIR / "confusion_matrix.png",
    "Figure 5: MNIST Confusion Matrix Showing High Correct Predictions Along the Diagonal",
    width_inches=4.8
)

add_heading_2("4.2 Alphanumeric Model Results (EMNIST)")
add_body_paragraph(
    "We trained our second model on the EMNIST Balanced dataset containing 47 character classes. Across 18,800 unseen test images, "
    "the model achieved 87.91% accuracy (which is a strong result for 47 classes where letters like O/0 and I/1 look very similar). "
    "Figure 6 shows the EMNIST learning progress across 6 training rounds, and Figure 7 shows the 47-class confusion matrix."
)

add_image_with_caption(
    RESULTS_DIR / "light_emnist_training.png",
    "Figure 6: EMNIST Alphanumeric Model Training Accuracy and Loss Curves",
    width_inches=5.6
)

add_image_with_caption(
    RESULTS_DIR / "light_emnist_confusion.png",
    "Figure 7: EMNIST 47-Class Confusion Matrix Evaluated on 18,800 Test Characters",
    width_inches=5.0
)

add_heading_2("4.3 Bank Cheque Scanning Results")
add_body_paragraph(
    "We tested our cheque scanner on three bank sample cheques (SBI, HDFC, ICICI) as well as real uploaded SBI cheque photos. "
    "Figure 8 shows an actual scanned cheque where green boxes mark the detected fields (Date, Payee, Amount, Account No, Cheque No) "
    "and cyan boxes mark each segmented character."
)

add_image_with_caption(
    RESULTS_DIR / "light_cheque_icici_annotated.png",
    "Figure 8: Bank Cheque Scanner Output with Field Boxes and Extracted Characters (ICICI Sample)",
    width_inches=5.6
)

p_tbl3 = doc.add_paragraph()
p_tbl3.paragraph_format.space_before = Pt(6)
p_tbl3.paragraph_format.space_after = Pt(3)
r_tt3 = p_tbl3.add_run("Table 3: Measured Test Results on Sample Cheques and Real Upload")
set_font(r_tt3, name="Times New Roman", size=10, bold=True, italic=True)

tbl3 = doc.add_table(rows=5, cols=5)
tbl3_w = [Inches(1.5), Inches(1.1), Inches(1.1), Inches(1.8), Inches(1.3)]
tbl3_h = ["Cheque Tested", "Amount Found", "Date Found", "Payee Name", "Confidence"]
tbl3_d = [
    ["SBI Sample", "Rs. 75,000", "18/08/2026", "ANKUSH SHARMA", "96.37%"],
    ["HDFC Sample", "Rs. 125,000", "05/12/2026", "PRIYA VERMA", "96.54%"],
    ["ICICI Sample", "Rs. 48,500", "12/01/2027", "CHANDIGARH UNIVERSITY", "96.25%"],
    ["Real SBI Photo", "Rs. 1,000", "10/02/2015", "Dilu Ranjan", "93.52%"]
]
style_table(tbl3, tbl3_w, tbl3_h, tbl3_d)

doc.add_page_break()


# ==============================================================================
# 5. SOURCES OF ERRORS
# ==============================================================================
add_heading_1("5. SOURCES OF ERRORS")

add_body_paragraph(
    "While testing our project on both handwritten drawings and real cheque photos, we observed a few common reasons why mistakes can happen:"
)

add_bullet("1. Similar Looking Letters and Digits: ", "In alphanumeric mode, characters like zero ('0') and letter 'O', or number '1' and capital 'I', look almost the same. To prevent this on cheques, we strictly use our digit-only model for number fields like Amount and Date.")
add_bullet("2. Touching or Joined Handwriting: ", "When someone writes in fast cursive handwriting, two letters touch each other. Because they are connected, cutting them into separate character boxes becomes difficult.")
add_bullet("3. Printed Text Near Handwriting: ", "Cheques have printed words like 'Rs.' right next to the amount box. Early in our testing, printed 'Rs.' was picked up as extra numbers. We fixed this by stripping printed labels before running digit recognition.")
add_bullet("4. Blurry Photos or Dark Borders: ", "If a cheque photo uploaded by a user is low-resolution, blurry, or has thick black borders around it, accuracy drops. Our auto-border cropper helps reduce this issue.")
add_bullet("5. Very Thin Strokes on Canvas: ", "If a user draws very fast or faintly on a touchscreen, small breaks in the line can lower the model confidence slightly.")

doc.add_page_break()


# ==============================================================================
# 6. APPLICATIONS
# ==============================================================================
add_heading_1("6. APPLICATIONS")

add_body_paragraph(
    "Handwritten character recognition and document scanning have many practical uses in real life:"
)

add_bullet("1. Automated Bank Cheque Clearing: ", "Banks can scan deposited paper cheques automatically to read amounts, dates, and account numbers, cutting down manual verification time from days to seconds.")
add_bullet("2. Mobile Banking Deposit Apps: ", "Bank customers can take a photo of a cheque on their phone and let the app verify the payee and amount before submitting it.")
add_bullet("3. Postal & Courier Parcel Sorting: ", "Post offices use cameras and AI models to read handwritten PIN codes and city letters on envelopes to sort parcels quickly.")
add_bullet("4. School & College Form Digitization: ", "Colleges and government offices can automatically read student roll numbers, marks, and handwritten details from paper admission or exam forms.")
add_bullet("5. Teaching & AI Learning Tool: ", "Our interactive canvas and Neural Lab page allow students to draw characters and understand how deep learning sees shapes step by step.")

doc.add_page_break()


# ==============================================================================
# 7. OUTCOMES OF PROJECT
# ==============================================================================
add_heading_1("7. OUTCOMES OF PROJECT")

add_body_paragraph(
    "By the end of this project, we successfully built and tested a complete working web application that combines machine learning "
    "with real-world banking utility:"
)

add_bullet("• Built Two Accurate AI Models: ", "Successfully trained a 99.01% accurate digit recognition model (MNIST) and an 87.91% accurate 47-class alphanumeric model (EMNIST).")
add_bullet("• Solved a Real-World Use Case (Cheque Scanning): ", "Built an automated bank cheque scanner with an image upload option that extracts Amount, Date, Payee, Account Number, and MICR serial number while checking banking validation rules.")
add_bullet("• Clean Web Portal: ", "Integrated everything into a single Flask web app containing a Dual-Mode Drawing Canvas (Digits + Letters), an interactive Neural Lab visualizer, and the Bank Cheque Scanner.")
add_bullet("• Practical Team Learnings: ", "Through this project, we learned how to prepare messy real-world images for AI models, how to handle feedback constructively, and how to turn a basic college prototype into a practical application.")

# Save final docx
report_path = BASE_DIR / "DigitVision_AI_Project_Report.docx"
doc.save(str(report_path))
print(f"Report generated cleanly at: {report_path}")
