# 🚀 Sarathi
### AI-Enabled Socio-Economic Empowerment Platform for Self-Help Groups (SHGs)

**Bridging the gap between rural artisans and the formal economy through Voice-First Design, AI Marketing, and Digital Creditworthiness.**

---

## 📖 Overview
**Sarathi** is a holistic digital ecosystem designed to transform traditional Self-Help Groups (SHGs) into digitally enabled micro-enterprises. 

Rural women often face three critical barriers: **Digital Illiteracy**, **Lack of Market Access**, and **Financial Exclusion** (inability to get bank loans due to poor record-keeping). Sarathi solves these by integrating **Voice-to-Text technology**, **Automated Bookkeeping**, and **Generative AI** for marketing, creating a seamless bridge to the modern economy.

---

## 💡 Key Features

### 1. 🤖 AI-Powered Marketing & Marketplace
* **Zero-Edit Studio:** Rural users upload raw photos. Our integrated AI (using `rembg` & `Pillow`) automatically removes the background, adds a professional gradient canvas, and applies drop shadows—making products e-commerce ready instantly.
* **AI Marketing Generator:** One-click generation of platform-specific captions (WhatsApp, Instagram, Facebook) and email drafts to help SHGs market their products.
* **Product "Kahani" (Audio Story):** Artisans record a voice note explaining their product’s story, adding a personal, emotional touch for buyers.

### 2. 🎙️ Inclusive "Voice-First" Design
* **Multilingual Voice-to-Text:** Input fields (Name, Description, Location) are equipped with a microphone. Users speak in their local language (Hindi, Gujarati, etc.), and the system auto-transcribes it.
* **Accessible UI:** High-contrast, icon-driven interface designed specifically for semi-literate users.

### 3. 📊 Digital Financial Management
* **Automated Balance Sheets:** Replaces manual paper registers. SHGs digitally record savings, internal loans, and meeting minutes.
* **Creditworthiness Reports:** The system automatically generates professional **Income Statements** and **Financial Reports**, providing the verified digital evidence banks need to approve loans.

### 4. 🤝 Artisan Recruitment & Collaboration Hub
* **"Showcase Your Craft":** A dedicated portal for individual artisans to list their skills via voice input.
* **Privacy-First Handshake:** A "Double-Blind" connection system. SHGs can search for artisans, but contact details are revealed only *after* the artisan accepts the request, ensuring safety and privacy.

---

## 🔬 Research-Backed Solution
This project is not just a concept; it addresses specific problems identified in academic research:

| Problem Identified in Research | Sarathi's Solution | Validated By (Source) |
| :--- | :--- | :--- |
| **Loan Rejection:** Banks reject SHGs due to poor manual records. | **Digital Bookkeeping:** Auto-generates audit-ready Balance Sheets. | *Patterns of loan use... (2021)* |
| **Illiteracy Barrier:** Text-heavy apps fail in rural India. | **Voice-First UI:** Local language voice-to-text integration. | *Empowerment of Women SHGs... (2020)* |
| **Market Isolation:** Products stay local; low income. | **Global Marketplace:** AI-enhanced product listings & social sharing. | *Financial well-being of women... (2025)* |
| **Lack of Networking:** Isolated groups cannot scale. | **Collaboration Hub:** Connects SHGs with skilled artisans. | *Self-help groups and women empowerment (2025)* |

---

## 🛠️ Tech Stack

* **Backend:** Django (Python 3.x)
* **Database:** SQLite (Dev) / PostgreSQL (Prod)
* **Frontend:** HTML5, CSS3, Bootstrap 4, JavaScript (jQuery)
* **AI & Image Processing:**
    * `rembg` (U2Net for Background Removal)
    * `onnxruntime` (AI Inference)
    * `Pillow` (Image Manipulation & Canvas Generation)
* **Audio & Voice:**
    * Web Speech API (Browser-native Speech-to-Text)
    * HTML5 Media Recorder (Audio Story)

---

## ⚙️ Installation & Setup

### Prerequisites
* Python 3.10+
* pip

### Steps

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/yourusername/sarathi.git](https://github.com/yourusername/sarathi.git)
    cd sarathi
    ```

2.  **Create Virtual Environment**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
    *Note: `rembg` and `onnxruntime` might take a few minutes to install.*

4.  **Apply Migrations**
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

5.  **Create Superuser (For Admin Access)**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the Server**
    ```bash
    python manage.py runserver
    ```

7.  **Access the App**
    * Website: `http://127.0.0.1:8000/`
    * Admin Panel: `http://127.0.0.1:8000/admin/`

---

## 📸 Screenshots


*<img width="1902" height="939" alt="image" src="https://github.com/user-attachments/assets/1ff22ae8-ad84-46fd-86b7-eb59ced6c12e" />*
*<img width="1897" height="925" alt="image" src="https://github.com/user-attachments/assets/180514ce-ea0f-49b4-b878-44ee180ac987" />*



---

## 🔮 Future Scope
* **LLM Integration:** Using LLaMA or GPT-4 to create a Chatbot assistant for financial advice.
* **Offline Mode:** Allowing data entry without internet (syncs when online).
* **Blockchain Ledger:** For immutable financial records to further increase trust with banks.

---

## 👥 Contributors
* **Rutvik Prajapati** - Full Stack Development & AI Integration
* *Darshan Nyati* - AI Based Image Model Creation
* *Aakashchand Rajput* - Sahay ChatBot 
* *Saraothi Adhikary* - Marketing Based AI Creation
* *Megha Khandelwal* - Research Analysis
  

---

**Made with ❤️ for Rural India**
