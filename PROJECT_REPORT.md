# A PROJECT REPORT ON
# “DIGITVISION AI: HANDWRITTEN ALPHANUMERIC RECOGNITION & BANK CHEQUE SCANNER”

---

### **CHANDIGARH UNIVERSITY**
**Department of Computer Science and Engineering**  
**Academic Year: 2026**

| **Submitted by:** | **Submitted to:** |
|---|---|
| **1. [Student Name 1]** (UID: `2XBCSXXXX`) | **[Name of Faculty]** |
| **2. [Student Name 2]** (UID: `2XBCSXXXX`) | Assistant Professor / Associate Professor |
| **3. [Student Name 3]** (UID: `2XBCSXXXX`) | Department of Computer Science & Engineering |
| **4. [Student Name 4]** (UID: `2XBCSXXXX`) | Ecode: `[E-XXXXX]` |

---

## ACKNOWLEDGEMENT

We would like to express our sincere thanks to our project guide, **[Name of Faculty]**, Department of Computer Science and Engineering, Chandigarh University, for guiding us throughout this project. Their regular suggestions and practical feedback helped us improve our project from a simple digit recognition app into a real-world alphanumeric recognition and bank cheque scanning tool.

We are also thankful to our project evaluators for suggesting that we expand our model to read letters as well as numbers using the EMNIST dataset, and build a bank cheque scanner where users can upload cheque images for automated checking. That feedback made our project much more useful and practical.

Finally, we thank the Head of Department and Chandigarh University for giving us good lab facilities and a supportive learning environment, along with our friends and family for their encouragement.

**Team Members:**
1. [Student Name 1] (UID: `2XBCSXXXX`)
2. [Student Name 2] (UID: `2XBCSXXXX`)
3. [Student Name 3] (UID: `2XBCSXXXX`)
4. [Student Name 4] (UID: `2XBCSXXXX`)

---

## TABLE OF CONTENTS

1. **INTRODUCTION**
2. **REQUIREMENTS**
3. **METHODOLOGY**
4. **RESULTS AND DISCUSSION**
5. **SOURCES OF ERRORS**
6. **APPLICATIONS**
7. **OUTCOMES OF PROJECT**

---

## 1. INTRODUCTION

Reading handwritten text automatically is a very useful problem in computer vision and artificial intelligence. In our daily life, we see handwritten numbers and letters on bank cheques, postal parcels, admission forms, and exam answer sheets. Humans can read different handwriting styles quite easily, even if the writing is slightly tilted, large, or small. However, normal computer programs fail because everyone writes differently.

We built **DigitVision AI** to solve this problem using Deep Learning. First, we started with a web application where a user can draw any digit from 0 to 9 on the screen, and our trained AI model predicts the number immediately along with a confidence percentage. Later, based on evaluator feedback to connect this AI model to a real-world use case, we expanded our project in two major ways:

1. **Alphanumeric Recognition (EMNIST):** We trained a second AI model on the EMNIST dataset so the system can now read not only digits (`0` to `9`), but also English letters (`A` to `Z` and common lowercase letters).
2. **Bank Cheque Scanner with Upload Option:** We added a complete Bank Cheque Scanner page where users can either test sample cheques (SBI, HDFC, ICICI) or upload their own cheque photo. The system automatically finds and reads the Amount, Date, Payee Name, Account Number, and Cheque Number.

Our goal is to keep the entire workflow simple, fast, and easy to use for anyone through a normal web browser.

---

## 2. REQUIREMENTS

### 2.1 Software & Tools Used
- **Python (3.14):** The main programming language used to write the backend server and train the AI models.
- **TensorFlow / Keras:** Used to build, train, and save our Convolutional Neural Network (CNN) models for digits and letters.
- **Flask:** A lightweight Python web framework that connects our webpage buttons and canvas to our AI model.
- **OpenCV & Pillow (PIL):** Image libraries used to crop cheque borders, remove printed guidelines, and resize drawings to 28×28 pixels.
- **Windows OCR (`winocr`):** Helps locate words and printed labels accurately on real uploaded cheque photos.
- **HTML, CSS & JavaScript:** Used to build the drawing box, cheque upload page, and clean result cards in the web browser.

### 2.2 Hardware Used
- **Processor:** Standard multi-core laptop CPU (Intel Core i5 / i7 or AMD Ryzen 5 / 7).
- **RAM:** Minimum 8 GB RAM (needed smoothly when training on over 1 lakh character images).
- **Storage:** Around 2 to 3 GB free disk space for Python packages, MNIST/EMNIST datasets, and saved model files.

#### Table 1: Main Software & Tools Summary
| Area | Tool / Library | Why We Used It |
|:---|:---|:---|
| **AI Model Training** | TensorFlow / Keras | Train neural networks on MNIST (digits) and EMNIST (letters) |
| **Web Server** | Flask (Python) | Receive uploaded images and send AI predictions back |
| **Image Cleaning** | OpenCV & Pillow | Remove borders, clean lines, and resize images to 28×28 |
| **Document OCR** | `winocr` | Find exact positions of Payee, Date, and Amount on cheques |
| **User Interface** | HTML, CSS, JS | Drawing canvas, sample buttons, and file upload option |

---

## 3. METHODOLOGY

To make DigitVision AI accurate and reliable, we divided the working process into simple, clear stages.

### 3.1 Training Two AI Models (Digits & Alphanumeric)
We trained two separate Convolutional Neural Network (CNN) models depending on what needs to be recognized:
1. **Digit Model (MNIST Dataset):** Trained on 60,000 handwritten digit images (`0` to `9`). Because it only has 10 choices, it gives very high accuracy (**99.01%**) on numerical fields like Cheque Amount, Date, and Account Number.
2. **Alphanumeric Model (EMNIST Balanced Dataset):** Trained on 1,12,800 images covering 47 classes (digits `0–9`, capital letters `A–Z`, and distinct small letters like `a, b, d, e, f, g, h, n, q, r, t`). This model is used for reading names on cheques and recognizing letters drawn on the canvas.

During EMNIST data loading, we noticed that raw EMNIST images come rotated sideways and flipped. So we corrected every image orientation using a simple transpose step before training so that letters stand upright just like normal handwriting.

#### Table 2: Comparison Between Our Two Trained Models
| Feature | Digit Model (MNIST) | Alphanumeric Model (EMNIST) |
|:---|:---:|:---:|
| **Characters Supported** | 10 Digits (`0` to `9`) | 47 Classes (`0–9`, `A–Z`, `a–t`) |
| **Training Images** | 60,000 images | 1,12,800 images |
| **Test Images Checked** | 10,000 unseen images | 18,800 unseen images |
| **Final Accuracy** | **99.01%** | **87.91%** |

### 3.2 Cleaning & Preparing Drawings (5-Step Preprocessing)
When someone draws on a screen or when we cut a single character from a bank cheque, the image size is big and may have empty space around it. Our AI models strictly expect clean 28×28 pixel images. Every image goes through five steps before prediction: removing background noise, tightly cropping around the ink, resizing inside a 20×20 box while keeping its shape, placing it at the center of a 28×28 box, and converting pixel values between 0 and 1.

### 3.3 How the Bank Cheque Scanner Works
Reading a real bank cheque is much harder than reading a single drawing on a blank canvas because cheques contain printed box lines, underlines, bank logos, and labels like `'Rs.'` or `'PAY'`. When a user uploads a cheque image, our scanner performs these steps:
- **Step 1 (Auto Crop Outer Margins):** If the uploaded photo has black borders or empty space around the cheque paper, the scanner finds the main cheque rectangle and crops out the extra borders.
- **Step 2 (Find Fields & Ignore Printed Labels):** It looks for key sections on the cheque — Amount in Figures, Date, Payee Name, Account Number, and the 6-digit MICR Cheque Number — and ignores printed symbols like `'Rs.'` or `'₹'` so they are not mistaken for digits.
- **Step 3 (Cut Characters & Predict):** Each field is broken down into individual characters. Each character is passed to our AI model to get its prediction and confidence score.
- **Step 4 (Check Banking Rules):** Finally, the system checks basic CTS-2010 banking rules: whether the date looks valid, whether the amount is a clean number, and whether a 6-digit cheque serial number is present.

---

## 4. RESULTS AND DISCUSSION

### 4.1 Digit Model Results (MNIST)
When tested on 10,000 unseen handwritten digit images, the MNIST digit model correctly identified 9,901 digits, giving an overall accuracy of **99.01%**. The training and validation curves go up smoothly together, meaning the model learned well without just memorizing the training pictures.

### 4.2 Alphanumeric Model Results (EMNIST)
We trained our second model on the EMNIST Balanced dataset containing 47 character classes. Across 18,800 unseen test images, the model achieved **87.91%** accuracy (which is a strong result for 47 classes where letters like O/0 and I/1 look very similar).

### 4.3 Bank Cheque Scanning Results
We tested our cheque scanner on three bank sample cheques (SBI, HDFC, ICICI) as well as real uploaded SBI cheque photos.

#### Table 3: Measured Test Results on Sample Cheques and Real Upload
| Cheque Tested | Amount Found | Date Found | Payee Name | Confidence |
|:---|:---:|:---:|:---:|:---:|
| **SBI Sample** | Rs. 75,000 | 18/08/2026 | ANKUSH SHARMA | 96.37% |
| **HDFC Sample** | Rs. 125,000 | 05/12/2026 | PRIYA VERMA | 96.54% |
| **ICICI Sample** | Rs. 48,500 | 12/01/2027 | CHANDIGARH UNIVERSITY | 96.25% |
| **Real SBI Photo** | Rs. 1,000 | 10/02/2015 | Dilu Ranjan | 93.52% |

---

## 5. SOURCES OF ERRORS

While testing our project on both handwritten drawings and real cheque photos, we observed a few common reasons why mistakes can happen:
1. **Similar Looking Letters and Digits:** In alphanumeric mode, characters like zero (`0`) and letter `O`, or number `1` and capital `I`, look almost the same. To prevent this on cheques, we strictly use our digit-only model for number fields like Amount and Date.
2. **Touching or Joined Handwriting:** When someone writes in fast cursive handwriting, two letters touch each other. Because they are connected, cutting them into separate character boxes becomes difficult.
3. **Printed Text Near Handwriting:** Cheques have printed words like `'Rs.'` right next to the amount box. Early in our testing, printed `'Rs.'` was picked up as extra numbers. We fixed this by stripping printed labels before running digit recognition.
4. **Blurry Photos or Dark Borders:** If a cheque photo uploaded by a user is low-resolution, blurry, or has thick black borders around it, accuracy drops. Our auto-border cropper helps reduce this issue.
5. **Very Thin Strokes on Canvas:** If a user draws very fast or faintly on a touchscreen, small breaks in the line can lower the model confidence slightly.

---

## 6. APPLICATIONS

Handwritten character recognition and document scanning have many practical uses in real life:
1. **Automated Bank Cheque Clearing:** Banks can scan deposited paper cheques automatically to read amounts, dates, and account numbers, cutting down manual verification time from days to seconds.
2. **Mobile Banking Deposit Apps:** Bank customers can take a photo of a cheque on their phone and let the app verify the payee and amount before submitting it.
3. **Postal & Courier Parcel Sorting:** Post offices use cameras and AI models to read handwritten PIN codes and city letters on envelopes to sort parcels quickly.
4. **School & College Form Digitization:** Colleges and government offices can automatically read student roll numbers, marks, and handwritten details from paper admission or exam forms.
5. **Teaching & AI Learning Tool:** Our interactive canvas and Neural Lab page allow students to draw characters and understand how deep learning sees shapes step by step.

---

## 7. OUTCOMES OF PROJECT

By the end of this project, we successfully built and tested a complete working web application that combines machine learning with real-world banking utility:
- **Built Two Accurate AI Models:** Successfully trained a 99.01% accurate digit recognition model (MNIST) and an 87.91% accurate 47-class alphanumeric model (EMNIST).
- **Solved a Real-World Use Case (Cheque Scanning):** Built an automated bank cheque scanner with an image upload option that extracts Amount, Date, Payee, Account Number, and MICR serial number while checking banking validation rules.
- **Clean Web Portal:** Integrated everything into a single Flask web app containing a Dual-Mode Drawing Canvas (Digits + Letters), an interactive Neural Lab visualizer, and the Bank Cheque Scanner.
- **Practical Team Learnings:** Through this project, we learned how to prepare messy real-world images for AI models, how to handle feedback constructively, and how to turn a basic college prototype into a practical application.
