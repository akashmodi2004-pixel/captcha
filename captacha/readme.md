# 🧩 CAPTCHA OCR Runner

A lightweight tool that runs OCR (Optical Character Recognition) on CAPTCHA images using AI models such as Groq or OpenAI multimodal models.

---

## 📦 Dependencies

Make sure you have **`uv`** installed on your local system:

```bash
brew install uv
```

---

## 🚀 Setup Instructions

### 1. Clone the repository
```bash
git clone <your_repo_url>
cd CAPTCHA
```

### 2. Configure the environment
- Rename `local.env` → `.env`
- Open `.env` and update:
  ```bash
  GROQ_API_KEY=<your_api_key_here>
  ```

### 3. Install dependencies
```bash
uv sync
```

### 4. Activate virtual environment
```bash
source .venv/bin/activate
```

---

## ▶️ Run the Application

Once the environment is set up, execute the following command:

```bash
python -m main
```

### What this does:
- Processes all CAPTCHA images defined in the `images` dictionary inside `main.py`
- Prints both:
  - The **generated OCR result**
  - The **actual expected output**

---

## 🧠 How It Works

- The script loads CAPTCHA images.  
- Sends them to the configured AI model (Groq or OpenAI).  
- Performs OCR or visual reasoning as per your system prompt.  
- Compares results against expected values to test accuracy.

---

## 📁 Project Structure

```
CAPTCHA/
│
├── main.py              # Entry point – runs the OCR logic
├── images/              # Contains CAPTCHA test images
├── local.env            # Sample environment file
├── .env                 # Actual environment configuration (after renaming)
├── README.md            # Project documentation
└── requirements.txt     # Auto-managed by uv
```

---

## 🧰 Troubleshooting

- **Missing `uv` command:**  
  Install via Homebrew → `brew install uv`

- **Invalid API key:**  
  Double-check your `.env` file for the correct `GROQ_API_KEY`.

- **Environment not activated:**  
  Run `source .venv/bin/activate` before executing `python -m main`.

---

## ✅ Example Output

```text
Processing image: captcha_1.png
Generated Result: X7D9K
Expected Output:  X7D9K
✅ Match
```

---

## 🧑‍💻 Author

Created by **Akash Modi**  
For AI-based CAPTCHA OCR experimentation and benchmarking.

---

## 📜 License

This project is released under the **MIT License**.
