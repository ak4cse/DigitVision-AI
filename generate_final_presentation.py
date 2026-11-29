import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # blank layout

    # Color Palette - Modern High-Tech Executive Dark Mode
    BG_COLOR = RGBColor(11, 15, 29)          # Deep Charcoal/Navy #0B0F1D
    CARD_BG = RGBColor(21, 30, 50)           # Dark Slate #151E32
    CARD_BORDER = RGBColor(42, 58, 102)      # Subtle Border #2A3A66
    CARD_BG_ACTIVE = RGBColor(26, 38, 64)    # Active Slate
    CYAN = RGBColor(0, 240, 255)             # Electric Cyan #00F0FF
    BLUE = RGBColor(56, 189, 248)            # Sky Blue #38BDF8
    PURPLE = RGBColor(167, 139, 250)         # Lavender/Purple #A78BFA
    GREEN = RGBColor(52, 211, 153)           # Emerald Green #34D399
    ORANGE = RGBColor(251, 146, 60)          # Amber/Orange #FB923C
    TEXT_WHITE = RGBColor(255, 255, 255)     # Crisp White
    TEXT_MUTED = RGBColor(148, 163, 184)     # Slate 400
    TEXT_LIGHT = RGBColor(226, 232, 240)     # Slate 200

    def apply_bg(slide):
        bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = BG_COLOR
        bg_shape.line.fill.background()
        return bg_shape

    def add_card(slide, left, top, width, height, bg=CARD_BG, border=CARD_BORDER, border_width=1):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg
        if border:
            card.line.color.rgb = border
            card.line.width = Pt(border_width)
        else:
            card.line.fill.background()
        return card

    def add_header(slide, category, title, subtitle=None):
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(11.7), Inches(1.1))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        # Category Badge text
        p0 = tf.paragraphs[0]
        p0.text = category.upper()
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = CYAN
        p0.space_after = Pt(2)
        
        # Title
        p1 = tf.add_paragraph()
        p1.text = title
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE
        
        if subtitle:
            p1.space_after = Pt(2)
            p2 = tf.add_paragraph()
            p2.text = subtitle
            p2.font.size = Pt(13)
            p2.font.color.rgb = TEXT_MUTED

    def add_speaker_notes(slide, notes_text):
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text

    # ==========================================
    # SLIDE 1: HERO TITLE SLIDE
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    apply_bg(s1)

    # Decorative top accent bar
    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(2.5), Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = CYAN
    top_bar.line.fill.background()

    # Main Title box
    tb1 = s1.shapes.add_textbox(Inches(0.8), Inches(1.1), Inches(11.7), Inches(2.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    
    p = tf1.paragraphs[0]
    p.text = "DIGITVISION AI"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE

    p = tf1.add_paragraph()
    p.text = "Deep Learning Handwritten Alphanumeric Recognition & Automated Bank Cheque Scanner"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = BLUE
    p.space_after = Pt(8)

    p = tf1.add_paragraph()
    p.text = "Major Capstone Project Presentation  •  Department of Computer Science & Engineering  •  Chandigarh University"
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_MUTED

    # 4 Key Stat Badges across the middle
    badge_data = [
        ("99.01%", "MNIST Digit Accuracy", CYAN),
        ("87.91%", "EMNIST 47-Class Alphanumeric", PURPLE),
        ("CTS-2010", "Bank Cheque Rule Verification", GREEN),
        ("< 15 ms", "Real-Time Neural Inference", ORANGE)
    ]
    for i, (val, lbl, col) in enumerate(badge_data):
        bx = Inches(0.8 + i * 2.98)
        by = Inches(3.4)
        add_card(s1, bx, by, Inches(2.8), Inches(1.3), CARD_BG, col, 1.5)
        
        box = s1.shapes.add_textbox(bx + Inches(0.2), by + Inches(0.15), Inches(2.4), Inches(1.0))
        btf = box.text_frame
        btf.word_wrap = True
        
        bp1 = btf.paragraphs[0]
        bp1.text = val
        bp1.font.size = Pt(26)
        bp1.font.bold = True
        bp1.font.color.rgb = col
        
        bp2 = btf.add_paragraph()
        bp2.text = lbl
        bp2.font.size = Pt(11)
        bp2.font.color.rgb = TEXT_LIGHT

    # Bottom Submission Info Card
    add_card(s1, Inches(0.8), Inches(5.0), Inches(11.73), Inches(1.8), CARD_BG, CARD_BORDER)
    infobox = s1.shapes.add_textbox(Inches(1.1), Inches(5.15), Inches(11.1), Inches(1.5))
    itf = infobox.text_frame
    itf.word_wrap = True

    ip1 = itf.paragraphs[0]
    ip1.text = "SUBMITTED FOR FINAL EXTERNAL EVALUATION"
    ip1.font.size = Pt(11)
    ip1.font.bold = True
    ip1.font.color.rgb = CYAN
    ip1.space_after = Pt(4)

    ip2 = itf.add_paragraph()
    ip2.text = "Submitted By:  Team DigitVision AI (Roll Numbers / UIDs: 2XBCSXXXX, 2XBCSXXXX, 2XBCSXXXX, 2XBCSXXXX)"
    ip2.font.size = Pt(13)
    ip2.font.bold = True
    ip2.font.color.rgb = TEXT_WHITE
    ip2.space_after = Pt(2)

    ip3 = itf.add_paragraph()
    ip3.text = "Under the Guidance of:  Department of Computer Science & Engineering Faculty, Chandigarh University"
    ip3.font.size = Pt(12)
    ip3.font.color.rgb = TEXT_LIGHT

    add_speaker_notes(s1, 
        "Good morning respected external examiners and faculty members. "
        "Today we are presenting our major project: DigitVision AI. "
        "This project bridges the gap between academic handwriting recognition and real-world banking automation. "
        "We built a dual-model neural network system trained on MNIST and EMNIST, integrated with an end-to-end "
        "CTS-2010 bank cheque scanner that extracts numerical amounts, dates, payee names, and MICR codes with real-time confidence scoring."
    )

    # ==========================================
    # SLIDE 2: THE REAL-WORLD PROBLEM & MOTIVATION
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    apply_bg(s2)
    add_header(s2, "Problem Statement & Context", "Why Handwriting Recognition is Tough & Why Cheques Need Automation",
               "Overcoming human handwriting variability to modernize banking document processing.")

    # 3 Cards Layout: Problem 1, Problem 2, Problem 3
    col_w = Inches(3.75)
    gap = Inches(0.24)
    y_top = Inches(1.8)
    card_h = Inches(4.9)

    problems = [
        ("The Handwriting Dilemma", CYAN, [
            ("Infinite Stroke Variability", "Every individual has a unique writing style: variations in slant, line thickness, curvature, and pressure."),
            ("Touching & Cursive Writing", "In natural writing, adjacent characters often touch or overlap, breaking standard spatial segmentation."),
            ("Ambiguous Character Pairs", "Digits and letters share near-identical morphology: '0' vs 'O', '1' vs 'I', '8' vs 'B', and '5' vs 'S'.")
        ]),
        ("The Banking Industry Bottleneck", ORANGE, [
            ("CTS-2010 Clearing Latency", "Physical paper cheques in India still take 24–48 hours for clearing through National Automated Clearing House (NACH)."),
            ("Human Fatigue & Transcription Errors", "Manual data entry operators process thousands of cheques daily, leading to transcription and verification errors."),
            ("High Clearing Costs", "Financial institutions spend millions annually on manual verification, physical scanning, and clearing center operations.")
        ]),
        ("Our Engineering Solution", GREEN, [
            ("Dual-Model Neural Architecture", "Separate specialized CNN models: 10-class Digit Expert (99.01%) for amounts and 47-class Alphanumeric Expert for names."),
            ("5-Step Character Preprocessing", "Noise filtering, bounding box cropping, aspect-ratio preservation, and center-of-mass centering."),
            ("Automated CTS-2010 Validation", "End-to-end scanner with outer border removal, field localization, and immediate banking sanity verification.")
        ])
    ]

    for i, (title, color, items) in enumerate(problems):
        cx = Inches(0.8 + i * (3.75 + 0.24))
        add_card(s2, cx, y_top, col_w, card_h, CARD_BG, color, 1.2)
        
        tb = s2.shapes.add_textbox(cx + Inches(0.25), y_top + Inches(0.25), col_w - Inches(0.5), card_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(17)
        p.font.bold = True
        p.font.color.rgb = color
        p.space_after = Pt(14)
        
        for subtitle_item, desc_item in items:
            p_sub = tf.add_paragraph()
            p_sub.text = "• " + subtitle_item
            p_sub.font.size = Pt(13)
            p_sub.font.bold = True
            p_sub.font.color.rgb = TEXT_WHITE
            
            p_desc = tf.add_paragraph()
            p_desc.text = desc_item
            p_desc.font.size = Pt(11)
            p_desc.font.color.rgb = TEXT_MUTED
            p_desc.space_after = Pt(10)

    add_speaker_notes(s2,
        "Here we establish the core motivation. Most academic projects stop at classifying isolated MNIST digits. "
        "However, in real banking applications, cheques present enormous challenges: touching cursive letters, ambiguous shapes like 0 and O, "
        "and physical background noise. Banks still spend significant time and money on manual cheque clearing. "
        "Our project directly addresses this by combining a dual-model CNN approach with automated cheque document processing."
    )

    # ==========================================
    # SLIDE 3: PROJECT EVOLUTION & OBJECTIVES
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    apply_bg(s3)
    add_header(s3, "Project Evolution", "From an Academic Prototype to an Industrial Banking Tool",
               "How constructive feedback transformed DigitVision AI into a complete document intelligence suite.")

    # 3 Phase Cards
    phases = [
        ("Phase 1: Baseline Prototype", "Single Digit Recognition (MNIST)", CYAN, [
            ("Core Focus", "Handwritten digits 0 through 9 on a browser canvas."),
            ("Trained Model", "CNN with 2 Conv layers + MaxPool + Dense, achieving 99.01% accuracy."),
            ("Limitation", "Only recognized isolated digits. Could not read letters, words, or documents."),
            ("Milestone", "Verified neural inference pipeline and real-time Flask integration.")
        ]),
        ("Phase 2: Evaluator Feedback", "Alphanumeric Expansion (EMNIST)", PURPLE, [
            ("Feedback Received", "External review suggested extending from 10 digits to alphanumeric writing."),
            ("Dataset Adopted", "EMNIST Balanced dataset with 112,800 images across 47 classes."),
            ("Technical Fix", "Corrected vertical transposition and horizontal flip intrinsic to raw EMNIST."),
            ("Milestone", "Model reads capital letters A–Z, numbers 0–9, and common lowercase letters.")
        ]),
        ("Phase 3: Real-World Utility", "CTS-2010 Bank Cheque Scanner", GREEN, [
            ("Industrial Application", "Full automated banking scanner with custom image upload."),
            ("Field Localization", "Detects Amount in Figures, Date, Payee Name, Account No, and MICR."),
            ("Rule Engine", "Verifies CTS-2010 compliance, numeric amount sanity, and date structure."),
            ("Milestone", "Tested successfully on ICICI, SBI, and HDFC cheques with >95% confidence.")
        ])
    ]

    for i, (phase_num, phase_title, color, bullets) in enumerate(phases):
        cx = Inches(0.8 + i * (3.75 + 0.24))
        add_card(s3, cx, y_top, col_w, card_h, CARD_BG, color, 1.2)
        
        tb = s3.shapes.add_textbox(cx + Inches(0.25), y_top + Inches(0.25), col_w - Inches(0.5), card_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = phase_num.upper()
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = color
        
        p2 = tf.add_paragraph()
        p2.text = phase_title
        p2.font.size = Pt(16)
        p2.font.bold = True
        p2.font.color.rgb = TEXT_WHITE
        p2.space_after = Pt(14)
        
        for heading, body in bullets:
            ph = tf.add_paragraph()
            ph.text = "• " + heading + ":"
            ph.font.size = Pt(12)
            ph.font.bold = True
            ph.font.color.rgb = color
            
            pb = tf.add_paragraph()
            pb.text = body
            pb.font.size = Pt(11)
            pb.font.color.rgb = TEXT_LIGHT
            pb.space_after = Pt(8)

    add_speaker_notes(s3,
        "It is important to explain how this project evolved. In our initial review, our prototype only recognized single digits. "
        "Our faculty evaluators challenged us to build a real-world application. "
        "We responded by training a second alphanumeric model on EMNIST with 47 classes and building an automated CTS-2010 bank cheque scanner. "
        "This turned our college project into a practical fintech case study."
    )

    # ==========================================
    # SLIDE 4: END-TO-END SYSTEM ARCHITECTURE
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    apply_bg(s4)
    add_header(s4, "System Engineering", "Three-Tier High-Performance Architecture",
               "Seamless integration between modern web interfaces, processing backends, and neural models.")

    # Left: Architecture Diagram if available, Right: 3 Tier explanation cards
    arch_img_path = os.path.join("results", "diagram_architecture.png")
    if not os.path.exists(arch_img_path):
        arch_img_path = os.path.join("results", "light_architecture.png")

    if os.path.exists(arch_img_path):
        s4.shapes.add_picture(arch_img_path, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8))
        right_x = Inches(7.1)
        right_w = Inches(5.4)
    else:
        right_x = Inches(0.8)
        right_w = Inches(11.7)

    tiers = [
        ("Tier 1: Presentation & Interaction Layer", CYAN, 
         "HTML5 responsive drawing canvas with touch/stylus support, instant preview, sample cheque gallery (SBI, HDFC, ICICI), and drag-and-drop cheque image upload."),
        ("Tier 2: Preprocessing & Routing Engine (Flask)", BLUE,
         "REST API endpoints (/predict, /scan-cheque, /inspect). Performs document boundary auto-cropping, OpenCV noise reduction, 5-step character normalization, and OCR field anchoring."),
        ("Tier 3: Dual Deep Learning Inference Engine", PURPLE,
         "TensorFlow/Keras runtime hosting two specialized models: 10-Class Digit CNN (for amounts & dates) and 47-Class Alphanumeric CNN (for payee names), backed by CTS-2010 validation logic.")
    ]

    for i, (t_title, t_col, t_desc) in enumerate(tiers):
        ty = Inches(1.8 + i * 1.65)
        add_card(s4, right_x, ty, right_w, Inches(1.45), CARD_BG, t_col, 1.2)
        
        tb = s4.shapes.add_textbox(right_x + Inches(0.2), ty + Inches(0.12), right_w - Inches(0.4), Inches(1.2))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = t_title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = t_col
        p.space_after = Pt(4)
        
        p2 = tf.add_paragraph()
        p2.text = t_desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_LIGHT

    add_speaker_notes(s4,
        "Here is our system architecture. We divided the application into three decoupled tiers. "
        "Tier 1 handles user interactions—both freehand drawing and cheque image uploads. "
        "Tier 2 is our Flask server which runs OpenCV for image cleaning, boundary cropping, and coordinate mapping. "
        "Tier 3 is our dual deep learning engine where requests are routed to the digit model or alphanumeric model depending on the field."
    )

    # ==========================================
    # SLIDE 5: 5-STEP CHARACTER PREPROCESSING PIPELINE
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    apply_bg(s5)
    add_header(s5, "Computer Vision Pipeline", "5-Step Image Preprocessing & Normalization",
               "How raw canvas strokes and cheque crops are transformed into model-ready 28x28 tensors.")

    # Image on top or left, cards underneath
    prep_img_path = os.path.join("results", "diagram_preprocessing.png")
    if not os.path.exists(prep_img_path):
        prep_img_path = os.path.join("results", "light_preprocessing.png")

    if os.path.exists(prep_img_path):
        s5.shapes.add_picture(prep_img_path, Inches(0.8), Inches(1.75), Inches(11.73), Inches(2.2))
        cards_y = Inches(4.15)
        card_h_s5 = Inches(2.55)
    else:
        cards_y = Inches(1.8)
        card_h_s5 = Inches(4.9)

    steps = [
        ("Step 1: Invert & Threshold", CYAN, "Convert to grayscale; apply threshold so ink is pure white and background is pure black."),
        ("Step 2: Bounding Box", BLUE, "Find nonzero ink pixels and tightly crop out all empty margins around the character."),
        ("Step 3: Aspect Scale (20x20)", PURPLE, "Scale the longest dimension to 20 pixels using Lanczos interpolation, preserving original stroke ratio."),
        ("Step 4: Centering (28x28)", GREEN, "Embed the 20x20 character onto a blank 28x28 canvas aligned by geometric center / center-of-mass."),
        ("Step 5: [0.0, 1.0] Float", ORANGE, "Divide pixel values (0–255) by 255.0 to yield normalized single-channel tensor ready for CNN.")
    ]

    step_w = Inches(2.22)
    step_gap = Inches(0.15)
    for i, (stitle, scol, sdesc) in enumerate(steps):
        sx = Inches(0.8 + i * (2.22 + 0.15))
        add_card(s5, sx, cards_y, step_w, card_h_s5, CARD_BG, scol, 1.2)
        
        tb = s5.shapes.add_textbox(sx + Inches(0.12), cards_y + Inches(0.12), step_w - Inches(0.24), card_h_s5 - Inches(0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = stitle
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = scol
        p.space_after = Pt(6)
        
        p2 = tf.add_paragraph()
        p2.text = sdesc
        p2.font.size = Pt(10)
        p2.font.color.rgb = TEXT_LIGHT

    add_speaker_notes(s5,
        "In machine learning, data preparation determines model reliability. "
        "A common mistake when students feed drawings to MNIST models is improper scaling or inverted colors. "
        "Our 5-step pipeline guarantees that whether an input comes from a mouse stroke, a touch screen, or a cropped cheque box, "
        "it is inverted, tightly bounded, resized to 20x20 without distortion, centered into a 28x28 matrix, and normalized to float values between 0 and 1."
    )

    # ==========================================
    # SLIDE 6: DUAL NEURAL NETWORK ARCHITECTURE
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    apply_bg(s6)
    add_header(s6, "Deep Learning Architecture", "Dual CNN Models: Digit Specialist vs. Alphanumeric Generalist",
               "Targeted model specialization designed to maximize precision across different cheque fields.")

    # Two big comparison columns
    card_w_s6 = Inches(5.72)
    gap_s6 = Inches(0.29)
    y_s6 = Inches(1.8)
    h_s6 = Inches(4.9)

    # Left: MNIST Model
    add_card(s6, Inches(0.8), y_s6, card_w_s6, h_s6, CARD_BG, CYAN, 1.5)
    tb_m = s6.shapes.add_textbox(Inches(1.05), y_s6 + Inches(0.2), card_w_s6 - Inches(0.5), h_s6 - Inches(0.4))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True

    p = tf_m.paragraphs[0]
    p.text = "MODEL 1: DIGIT EXPERT (MNIST)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.space_after = Pt(8)

    p_spec1 = tf_m.add_paragraph()
    p_spec1.text = "• Specialized Role: Cheque Amounts, Dates, Account Numbers, & MICR"
    p_spec1.font.size = Pt(12)
    p_spec1.font.bold = True
    p_spec1.font.color.rgb = TEXT_WHITE
    p_spec1.space_after = Pt(6)

    m1_points = [
        ("Architecture", "Conv2D(32, 3x3) -> MaxPool(2x2) -> Conv2D(64, 3x3) -> MaxPool(2x2) -> Flatten -> Dense(64, ReLU) -> Dropout(0.25) -> Dense(10, Softmax)"),
        ("Dataset & Scale", "60,000 Training samples, 10,000 Test samples (Digits 0 to 9)"),
        ("Validation Accuracy", "99.01% held-out test accuracy, 0.0323 test loss"),
        ("Inference Latency", "1.2 ms per character on CPU (ultra-fast throughput)"),
        ("Why It Matters", "By restricting output space to 10 numerical classes, zero-error classification is achieved on critical monetary fields.")
    ]
    for lbl, val in m1_points:
        p_lbl = tf_m.add_paragraph()
        p_lbl.text = f"• {lbl}: {val}"
        p_lbl.font.size = Pt(11)
        p_lbl.font.color.rgb = TEXT_LIGHT
        p_lbl.space_after = Pt(4)

    # Right: EMNIST Model
    add_card(s6, Inches(0.8 + 5.72 + 0.29), y_s6, card_w_s6, h_s6, CARD_BG, PURPLE, 1.5)
    tb_e = s6.shapes.add_textbox(Inches(0.8 + 5.72 + 0.29 + 0.25), y_s6 + Inches(0.2), card_w_s6 - Inches(0.5), h_s6 - Inches(0.4))
    tf_e = tb_e.text_frame
    tf_e.word_wrap = True

    p = tf_e.paragraphs[0]
    p.text = "MODEL 2: ALPHANUMERIC EXPERT (EMNIST)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = PURPLE
    p.space_after = Pt(8)

    p_spec2 = tf_e.add_paragraph()
    p_spec2.text = "• Specialized Role: Cheque Payee Names & Freehand Canvas Letters"
    p_spec2.font.size = Pt(12)
    p_spec2.font.bold = True
    p_spec2.font.color.rgb = TEXT_WHITE
    p_spec2.space_after = Pt(6)

    m2_points = [
        ("Architecture", "Conv2D(32) -> MaxPool -> Conv2D(64) -> MaxPool -> Conv2D(128) -> Flatten -> Dense(128, ReLU) -> Dropout(0.3) -> Dense(47, Softmax)"),
        ("Dataset & Scale", "EMNIST Balanced: 112,800 Training images, 18,800 Test images (47 classes: 0-9, A-Z, a-t)"),
        ("Validation Accuracy", "87.91% held-out test accuracy across 47 complex classes"),
        ("Orientation Fix", "Raw EMNIST images are mirrored and flipped sideways; our pipeline automatically transposes and flips them during loading."),
        ("Why It Matters", "Allows reading human-written Payee names like 'CHANDIGARH UNIVERSITY' or 'ANKUSH SHARMA'.")
    ]
    for lbl, val in m2_points:
        p_lbl = tf_e.add_paragraph()
        p_lbl.text = f"• {lbl}: {val}"
        p_lbl.font.size = Pt(11)
        p_lbl.font.color.rgb = TEXT_LIGHT
        p_lbl.space_after = Pt(4)

    add_speaker_notes(s6,
        "Here we discuss our dual neural network approach. "
        "A common pitfall is using one 47-class model for everything, which introduces confusion between 0 and O or 1 and I. "
        "We solved this by using our 99.01% MNIST model specifically for numerical fields like Amount and Date, "
        "and our 47-class EMNIST model for text fields like Payee names. "
        "We also discovered that raw EMNIST images come rotated 90 degrees and flipped; we wrote a custom transformation to fix that."
    )

    # ==========================================
    # SLIDE 7: BANK CHEQUE SCANNER & CTS-2010 WORKFLOW
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    apply_bg(s7)
    add_header(s7, "Cheque Document Intelligence", "CTS-2010 Bank Cheque Scanner & Validation Pipeline",
               "Automated multi-field extraction, printed noise elimination, and banking rule verification.")

    # Left: ICICI Annotated Cheque picture
    cheque_img_path = os.path.join("results", "light_cheque_icici_annotated.png")
    if os.path.exists(cheque_img_path):
        s7.shapes.add_picture(cheque_img_path, Inches(0.8), Inches(1.8), Inches(6.2), Inches(4.8))
        r_x = Inches(7.25)
        r_w = Inches(5.28)
    else:
        r_x = Inches(0.8)
        r_w = Inches(11.7)

    # Right: 4 Execution Cards
    cheque_steps = [
        ("1. Margin & Border Auto-Crop", CYAN, "Detects rectangular cheque paper boundary and strips dark surrounding margins, shadows, and scanner edges."),
        ("2. Multi-Zone Anchor Detection", BLUE, "Locates 5 CTS-2010 zones: Date box (DDMMYYYY), Payee strip, Amount in figures, Account box, and bottom MICR strip."),
        ("3. Printed Symbol Stripping", PURPLE, "Eliminates printed 'Rs.', '₹', and box outlines before passing character crops into the neural inference pipeline."),
        ("4. CTS-2010 Rule Verification", GREEN, "Automated compliance checks: validates date format, ensures amount is strictly numeric, and extracts 6-digit cheque serial number.")
    ]

    for i, (ctitle, ccol, cdesc) in enumerate(cheque_steps):
        cy = Inches(1.8 + i * 1.25)
        add_card(s7, r_x, cy, r_w, Inches(1.12), CARD_BG, ccol, 1.2)
        
        tb = s7.shapes.add_textbox(r_x + Inches(0.18), cy + Inches(0.08), r_w - Inches(0.36), Inches(0.95))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = ctitle
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = ccol
        p.space_after = Pt(2)
        
        p2 = tf.add_paragraph()
        p2.text = cdesc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_LIGHT

    add_speaker_notes(s7,
        "This slide highlights our Bank Cheque Scanner. In India, cheques follow the CTS-2010 standard. "
        "When an image is loaded or uploaded, the scanner auto-crops the paper borders, locates the five standard zones, "
        "strips interfering printed symbols like 'Rs.' or currency symbols, extracts each handwritten character, "
        "and validates compliance. On the left you see an actual scan of an ICICI cheque where Amount ₹48,500, Date 12012027, "
        "and Payee Chandigarh University were recognized automatically."
    )

    # ==========================================
    # SLIDE 8: LIVE PROTOTYPE DEMONSTRATION (TRANSITION SLIDE)
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    apply_bg(s8)
    add_header(s8, "Interactive System Walkthrough", "LIVE PROTOTYPE DEMONSTRATION",
               "Switching to the live application running on localhost:5000 to verify system capabilities.")

    # Big Central Hero Card for Live Demo
    add_card(s8, Inches(0.8), Inches(1.8), Inches(11.73), Inches(4.9), CARD_BG_ACTIVE, CYAN, 2.0)
    
    tb_demo = s8.shapes.add_textbox(Inches(1.2), Inches(2.1), Inches(10.9), Inches(4.3))
    tf_demo = tb_demo.text_frame
    tf_demo.word_wrap = True

    p = tf_demo.paragraphs[0]
    p.text = "► LIVE PROTOTYPE DEMONSTRATION AGENDA"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.space_after = Pt(14)

    demo_phases = [
        ("1. Real-Time Freehand Drawing Canvas", "Switch between 'Digits (0-9)' and 'Alphanumeric (47 Classes)'. Draw digit '7' and letter 'B'. Demonstrate sub-15ms prediction, real-time probability distribution bar, and confidence scoring."),
        ("2. Automated Cheque Scanning (Sample Decks)", "Load ICICI Bank sample cheque. Show instant bounding-box segmentation, extraction of ₹48,500, Date '12/01/2027', Payee 'CHANDIGARH UNIVERSITY', and CTS-2010 compliance check pass."),
        ("3. Custom Cheque Image Upload", "Upload user-provided SBI cheque photo. Demonstrate automatic black-margin cropping, noise filtering, and character extraction from real phone photography."),
        ("4. Neural Lab Deep-Dive (Explainable AI)", "Inspect intermediate feature activations (Conv2D layer 1 edges -> Conv2D layer 2 curves/loops -> Softmax distribution) to show how the CNN sees the input.")
    ]

    for dnum, dtext in demo_phases:
        p_num = tf_demo.add_paragraph()
        p_num.text = dnum
        p_num.font.size = Pt(14)
        p_num.font.bold = True
        p_num.font.color.rgb = TEXT_WHITE
        
        p_txt = tf_demo.add_paragraph()
        p_txt.text = dtext
        p_txt.font.size = Pt(11)
        p_txt.font.color.rgb = TEXT_MUTED
        p_txt.space_after = Pt(8)

    add_speaker_notes(s8,
        "[INSTRUCTOR ACTION: MINIMIZE PPT AND SWITCH TO BROWSER RUNNING http://localhost:5000] "
        "Respected examiners, we will now demonstrate our working application live. "
        "First, we draw a digit on our canvas to show real-time 15ms inference and confidence meters. "
        "Next, we switch to our Bank Cheque Scanner and scan the ICICI bank cheque, showing automated extraction of Amount, Date, Payee, and MICR. "
        "Then, we show the upload feature with a real cheque photo, and finally open our Neural Lab to inspect intermediate layer activations."
    )

    # ==========================================
    # SLIDE 9: EXPERIMENTAL RESULTS & PERFORMANCE EVALUATION
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    apply_bg(s9)
    add_header(s9, "Experimental Evaluation", "Model Performance, Metrics & Test Benchmarks",
               "Quantitative evaluation on held-out test datasets and bank cheque validation trials.")

    # 4 Stat Cards across top
    top_y = Inches(1.8)
    stat_w = Inches(2.78)
    stat_gap = Inches(0.2)
    stat_h = Inches(1.3)

    metrics_cards = [
        ("99.01%", "MNIST Test Accuracy", "10,000 Unseen Digits", CYAN),
        ("87.91%", "EMNIST Test Accuracy", "18,800 Unseen Characters", PURPLE),
        ("96.38%", "Cheque Confidence Avg", "ICICI, SBI & HDFC Trials", GREEN),
        ("< 15 ms", "End-to-End Latency", "Canvas to Prediction", ORANGE)
    ]
    for i, (val, lbl, sub, col) in enumerate(metrics_cards):
        sx = Inches(0.8 + i * (2.78 + 0.2))
        add_card(s9, sx, top_y, stat_w, stat_h, CARD_BG, col, 1.2)
        
        tb = s9.shapes.add_textbox(sx + Inches(0.15), top_y + Inches(0.1), stat_w - Inches(0.3), stat_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = val
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = col
        
        p2 = tf.add_paragraph()
        p2.text = lbl
        p2.font.size = Pt(11)
        p2.font.bold = True
        p2.font.color.rgb = TEXT_WHITE
        
        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.size = Pt(9.5)
        p3.font.color.rgb = TEXT_MUTED

    # Bottom Area: Table of Cheque Test Results + Summary
    btm_y = Inches(3.3)
    btm_h = Inches(3.4)
    add_card(s9, Inches(0.8), btm_y, Inches(11.73), btm_h, CARD_BG, CARD_BORDER)

    tb_tab = s9.shapes.add_textbox(Inches(1.05), btm_y + Inches(0.18), Inches(11.2), btm_h - Inches(0.36))
    tf_tab = tb_tab.text_frame
    tf_tab.word_wrap = True

    p = tf_tab.paragraphs[0]
    p.text = "BENCHMARK PERFORMANCE ON ACTUAL CHEQUE SAMPLES & PHOTO UPLOADS"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.space_after = Pt(10)

    rows = [
        ("SBI Sample Cheque", "₹ 75,000", "18/08/2026", "ANKUSH SHARMA", "96.37%", "PASS (CTS-2010 Compliant)"),
        ("HDFC Sample Cheque", "₹ 125,000", "05/12/2026", "PRIYA VERMA", "96.54%", "PASS (CTS-2010 Compliant)"),
        ("ICICI Sample Cheque", "₹ 48,500", "12/01/2027", "CHANDIGARH UNIVERSITY", "96.25%", "PASS (CTS-2010 Compliant)"),
        ("Real SBI Cheque Upload", "₹ 1,000", "10/02/2015", "Dilu Ranjan", "93.52%", "PASS (Borders Auto-Cropped)")
    ]

    header_p = tf_tab.add_paragraph()
    header_p.text = f"{'DOCUMENT TESTED':<22} | {'AMOUNT FOUND':<12} | {'DATE':<12} | {'PAYEE NAME':<24} | {'CONFIDENCE':<12} | {'STATUS'}"
    header_p.font.size = Pt(11)
    header_p.font.bold = True
    header_p.font.color.rgb = BLUE
    header_p.space_after = Pt(6)

    for doc, amt, dt, payee, conf, status in rows:
        rp = tf_tab.add_paragraph()
        rp.text = f"{doc:<22} | {amt:<12} | {dt:<12} | {payee:<24} | {conf:<12} | {status}"
        rp.font.size = Pt(10.5)
        rp.font.color.rgb = TEXT_LIGHT
        rp.space_after = Pt(4)

    sum_p = tf_tab.add_paragraph()
    sum_p.text = "Key Takeaway: The system achieves >96% confidence on synthetic/clear cheques and maintains >93% accuracy on real-world mobile camera photos with background patterns."
    sum_p.font.size = Pt(11)
    sum_p.font.bold = True
    sum_p.font.color.rgb = GREEN

    add_speaker_notes(s9,
        "Here are our measured experimental results. "
        "Our MNIST digit model achieved 99.01% accuracy across 10,000 held-out test samples. "
        "Our EMNIST model achieved 87.91% across 18,800 test samples. "
        "When evaluated on bank cheques, the system achieved over 96% average character confidence on sample cheques and 93.52% on real camera photos."
    )

    # ==========================================
    # SLIDE 10: TECHNICAL CHALLENGES & HOW WE SOLVED THEM
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    apply_bg(s10)
    add_header(s10, "Engineering & Error Analysis", "Key Technical Challenges & Our Solutions",
               "Real-world obstacles encountered during development and how we engineered around them.")

    card_w_s10 = Inches(5.72)
    card_h_s10 = Inches(2.3)
    y_top_s10 = Inches(1.8)
    y_btm_s10 = Inches(4.35)

    challenges = [
        ("Challenge 1: Ambiguous Characters ('0' vs 'O', '1' vs 'I')", CYAN,
         "Problem: Digits and capital letters look identical in handwriting, creating confusion.\n"
         "Solution: Context-Aware Field Routing. Numerical cheque fields (Amount, Date, MICR) are strictly routed to the 10-class Digit Expert, completely eliminating alphabetical confusion."),
        ("Challenge 2: Printed Currency Symbols ('Rs.', '₹', Boxes)", ORANGE,
         "Problem: Printed symbols adjacent to handwritten amounts were misclassified as extra digits.\n"
         "Solution: Label Neutralization Engine. Before digit segmentation, printed labels like 'Rs.' and box lines are detected and stripped, preventing corrupted amounts."),
        ("Challenge 3: Raw EMNIST Transposition & Orientation", PURPLE,
         "Problem: In the raw EMNIST dataset, images are stored rotated 90° clockwise and mirrored horizontally.\n"
         "Solution: Custom Ingestion Transform. Built a NumPy/TensorFlow pipeline that automatically transposes and flips character arrays to ensure characters stand upright."),
        ("Challenge 4: Noisy Photo Uploads & Dark Scanner Margins", GREEN,
         "Problem: Real camera photos often have dark surrounding margins, desk shadows, and slight perspective skew.\n"
         "Solution: Auto-Contour Cheque Cropping. Applied Otsu thresholding and contour hierarchy filtering to detect the rectangular cheque paper and crop out exterior margins.")
    ]

    for i, (title, col, body) in enumerate(challenges):
        col_idx = i % 2
        row_idx = i // 2
        cx = Inches(0.8 + col_idx * (5.72 + 0.29))
        cy = y_top_s10 if row_idx == 0 else y_btm_s10
        add_card(s10, cx, cy, card_w_s10, card_h_s10, CARD_BG, col, 1.2)
        
        tb = s10.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.15), card_w_s10 - Inches(0.4), card_h_s10 - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(4)
        
        for line in body.split("\n"):
            p2 = tf.add_paragraph()
            p2.text = line
            p2.font.size = Pt(10.5)
            p2.font.color.rgb = TEXT_WHITE if line.startswith("Solution:") else TEXT_LIGHT
            p2.space_after = Pt(2)

    add_speaker_notes(s10,
        "Examiners frequently ask about technical hurdles. Here are four specific challenges we solved: "
        "First, we solved the '0' vs 'O' ambiguity by context routing—amounts only use the digit model. "
        "Second, we stripped printed 'Rs.' labels so they wouldn't be read as extra digits. "
        "Third, we fixed the known EMNIST orientation rotation issue during training. "
        "Fourth, we implemented automated margin cropping so user-uploaded photos are properly bounded."
    )

    # ==========================================
    # SLIDE 11: REAL-WORLD APPLICATIONS & IMPACT
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    apply_bg(s11)
    add_header(s11, "Industrial Scope & Applications", "Real-World Deployment Scenarios & Business Impact",
               "How DigitVision AI can be applied across banking, logistics, and government administration.")

    app_w = Inches(2.78)
    app_gap = Inches(0.2)
    app_h = Inches(4.9)
    y_s11 = Inches(1.8)

    apps = [
        ("1. Automated Bank Clearing", CYAN, [
            ("CTS-2010 Automation", "Instant cheque validation in clearing houses, reducing clearing cycle from 2 business days to seconds."),
            ("NACH Integration", "Feeds verified numeric amounts directly into core banking systems without manual keying."),
            ("Audit Trail", "Generates confidence receipts and flagged crops for human review of low-confidence items.")
        ]),
        ("2. Mobile Cheque Deposit", BLUE, [
            ("Customer Banking Apps", "Allows banking customers to photograph cheques at home and instantly deposit them."),
            ("Pre-Submission Verification", "Verifies payee name match and numerical amount consistency before deposit submission."),
            ("Fraud Mitigation", "Early detection of mismatched words and figures or invalid dates.")
        ]),
        ("3. Postal & Courier Logistics", PURPLE, [
            ("Handwritten PIN Codes", "Rapid parcel sorting by reading handwritten Indian PIN codes and tracking numbers."),
            ("Address Sorting", "Identifies destination city names and street numbers automatically from package labels."),
            ("High Throughput", "Runs sub-15ms inference per digit on low-cost edge computing hardware.")
        ]),
        ("4. Exam & Form Digitization", GREEN, [
            ("Admission Forms", "Automated capture of handwritten student roll numbers, mobile numbers, and marks."),
            ("Government Records", "Digitization of public census forms and municipal tax applications."),
            ("Education / Explainable AI", "Neural Lab visualizer serves as an educational tool for training computer vision students.")
        ])
    ]

    for i, (title, col, bullets) in enumerate(apps):
        ax = Inches(0.8 + i * (2.78 + 0.2))
        add_card(s11, ax, y_s11, app_w, app_h, CARD_BG, col, 1.2)
        
        tb = s11.shapes.add_textbox(ax + Inches(0.18), y_s11 + Inches(0.18), app_w - Inches(0.36), app_h - Inches(0.36))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(10)
        
        for h_b, b_b in bullets:
            ph = tf.add_paragraph()
            ph.text = "• " + h_b
            ph.font.size = Pt(11)
            ph.font.bold = True
            ph.font.color.rgb = TEXT_WHITE
            
            pb = tf.add_paragraph()
            pb.text = b_b
            pb.font.size = Pt(10)
            pb.font.color.rgb = TEXT_MUTED
            pb.space_after = Pt(8)

    add_speaker_notes(s11,
        "Regarding industry relevance, this technology has direct applications: "
        "In banking, it can power automated clearing houses and mobile cheque deposit apps. "
        "In logistics, it can read handwritten PIN codes on parcels. "
        "In universities and government offices, it accelerates digitization of handwritten application forms."
    )

    # ==========================================
    # SLIDE 12: CONCLUSION, ROADMAP & DEFENSE Q&A
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    apply_bg(s12)
    add_header(s12, "Summary & Future Roadmap", "Project Conclusions & Examiner Defense Q&A",
               "Key deliverables achieved, future expansion scope, and readiness for questions.")

    card_w_s12 = Inches(5.72)
    card_h_s12 = Inches(4.9)
    y_s12 = Inches(1.8)

    # Left: Project Achievements & Conclusion
    add_card(s12, Inches(0.8), y_s12, card_w_s12, card_h_s12, CARD_BG, GREEN, 1.5)
    tb_c = s12.shapes.add_textbox(Inches(1.05), y_s12 + Inches(0.2), card_w_s12 - Inches(0.5), card_h_s12 - Inches(0.4))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True

    p = tf_c.paragraphs[0]
    p.text = "PROJECT DELIVERABLES SUMMARY"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = GREEN
    p.space_after = Pt(10)

    achievements = [
        ("Trained Dual AI Models", "Delivered 99.01% MNIST Digit CNN and 87.91% EMNIST 47-class Alphanumeric CNN."),
        ("CTS-2010 Cheque Scanner", "Engineered end-to-end scanner with border cropping, field segmentation, and rule checking."),
        ("Interactive Web Application", "Built Flask web application featuring a dual-mode canvas, cheque upload, and live confidence feedback."),
        ("Neural Lab Explainability", "Integrated real intermediate layer activation inspection (Explainable AI)."),
        ("Responsive Feedback Loop", "Successfully expanded project scope based on faculty guidance.")
    ]
    for ach_title, ach_desc in achievements:
        p1 = tf_c.add_paragraph()
        p1.text = f"✓ {ach_title}"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE
        
        p2 = tf_c.add_paragraph()
        p2.text = ach_desc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_LIGHT
        p2.space_after = Pt(6)

    # Right: Future Scope & Defense Ready
    add_card(s12, Inches(0.8 + 5.72 + 0.29), y_s12, card_w_s12, card_h_s12, CARD_BG_ACTIVE, CYAN, 1.5)
    tb_q = s12.shapes.add_textbox(Inches(0.8 + 5.72 + 0.29 + 0.25), y_s12 + Inches(0.2), card_w_s12 - Inches(0.5), card_h_s12 - Inches(0.4))
    tf_q = tb_q.text_frame
    tf_q.word_wrap = True

    p = tf_q.paragraphs[0]
    p.text = "FUTURE ROADMAP & EXAMINER Q&A"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.space_after = Pt(10)

    future_points = [
        ("Vision Transformers (TrOCR)", "Migrating to Transformer-based sequence-to-sequence models for connected cursive words."),
        ("Regional Indian Languages", "Extending support to Devanagari numerals and regional scripts."),
        ("Mobile Edge Deployment", "Porting lightweight TensorFlow Lite models to Android/iOS for offline edge scanning."),
        ("Automated Signature Verification", "Adding Siamese CNN network for cheque drawer signature authentication.")
    ]
    for fp_title, fp_desc in future_points:
        p1 = tf_q.add_paragraph()
        p1.text = f"→ {fp_title}"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE
        
        p2 = tf_q.add_paragraph()
        p2.text = fp_desc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_MUTED
        p2.space_after = Pt(6)

    p_thank = tf_q.add_paragraph()
    p_thank.text = "THANK YOU!"
    p_thank.font.size = Pt(18)
    p_thank.font.bold = True
    p_thank.font.color.rgb = CYAN
    p_thank.space_after = Pt(2)

    p_qa = tf_q.add_paragraph()
    p_qa.text = "We are now open for questions from the external examiners."
    p_qa.font.size = Pt(12)
    p_qa.font.color.rgb = TEXT_LIGHT

    add_speaker_notes(s12,
        "In conclusion, we have built a functional, tested, and high-accuracy document intelligence application. "
        "Our future work includes integrating Vision Transformers for cursive text and adding automated signature verification. "
        "We thank our guide, Chandigarh University, and the external examiners for their time. "
        "We are now ready for your questions."
    )

    output_path = "DigitVision_AI_Final_External_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to: {os.path.abspath(output_path)}")
    print(f"Total slides: {len(prs.slides)}")

if __name__ == "__main__":
    create_deck()
