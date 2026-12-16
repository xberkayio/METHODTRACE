# METHODTRACE

This project is a tool that analyzes **integrals**, explains which solving method fits and why, and **verifies the result symbolically**.

## 🚀 Introduction

METHODTRACE goes beyond giving an answer. It ranks the applicable methods using **explicit mathematical rules**, shows the evidence behind the recommended one, generates step-by-step solutions and checks the result by differentiating it.

## 📌 Usage

Type or paste an integral, or build it with the symbol buttons:

- **∫ x·e^(x²) dx** → U-Substitution
- **∫ x cos(x) dx** → Integration by Parts
- **∫ 1/(x²−1) dx** → Partial Fractions
- **∫ sin(x)² dx** → Trigonometric Methods
- **∫₀^π sin(x) dx** → Definite integral

Features:

- **Live preview** → Shows the integral in mathematical notation as you type.
- **Step-by-step solution** → Explains each transformation.
- **Decision tree** → Shows which rules matched and the evidence for each.
- **Verification** → Marks results as `VERIFIED`, `PARTIALLY VERIFIED` or `NOT VERIFIED`.
- **History** → Keeps your recent integrals in the browser.

API endpoints:

- **GET /api/v1/health** → Checks that the server is running.
- **POST /api/v1/preview** → Returns the LaTeX form of the input.
- **POST /api/v1/integrals/analyze** → Returns methods, steps, result and verification.

## 🛠 Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/xberkayio/METHODTRACE
```

```bash
cd METHODTRACE/backend
```

### 2️⃣ Create a Virtual Environment

Python 3.12 is recommended.

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3️⃣ Install and Run

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` in your browser. API documentation is available at `/docs`.

## 🧪 Tests

```bash
python -m pytest
```

## ⚠️ Limitations

- Step-by-step solutions cover direct rules, u-substitution, integration by parts, partial fractions with linear factors and basic trigonometric identities.
- Other integrals fall back to SymPy without steps, or are reported as unsupported.
- Improper integrals are not supported.
- There is no computation timeout, so add one before deploying publicly.

## 📄 License

MIT

# With ![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

## 💰 You can help me by Donating

[![BuyMeACoffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/xberkay-o)

####

<p align="center"> <img src="https://komarev.com/ghpvc/?username=xberkay-o&label=Profile%20views&color=0e75b6&style=flat" alt="xberkay-o" /> </p>