# 🔍 Public Footprint Auditor v2.1

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Kali%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

**Public Footprint Auditor** is a lightweight, command-line Python utility built for authorized public profile footprint checks, permission-based website contact auditing, non-GPS image EXIF inspection, personal privacy reviews, and local data export summaries.

---

## 👨‍💻 Developer

* **Author:** Asamullah Esafzai
* **GitHub:** [@asamullahesafzai](https://github.com/asamullahesafzai)
* **Repository:** [public-footprint-auditor](https://github.com/asamullahesafzai/public-footprint-auditor)

---

## ✨ Key Features

| Module | Description |
| :--- | :--- |
| **[01] Username Footprint Hunter** | Generates direct public profile URLs across major social and developer platforms (Instagram, GitHub, Reddit, Pinterest, TikTok, YouTube). |
| **[02] Public Profile Reference** | Validates username syntax and provides a quick public profile reference link with optional browser launch. |
| **[03] Authorized Contact Auditor** | Scans up to 5 explicitly authorized HTML pages for public email addresses and phone number candidates with built-in size and timeout safeguards. |
| **[04] Image Metadata Analyzer** | Extracts image dimensions, color mode, format, and non-GPS EXIF metadata safely without exposing location coordinates. |
| **[05] Personal Privacy Auditor** | Interactive security and privacy checklist covering 2FA, password hygiene, login activity, and connected third-party apps. |
| **[06] Own Export Folder Summary** | Scans your own locally downloaded account data export directory and summarizes JSON file counts and storage size. |
| **[07] HTML & JSON Report Generator** | Compiles persistent session findings into structured `intel_report.json` and styled `intel_report.html` reports. |

---

## 📁 Project Structure

```text
public-footprint-auditor/
├── auditor.py          # Main CLI application
├── requirements.txt    # Required Python dependencies
├── README.md           # Project documentation
├── .gitignore          # Excludes local reports and cache files
└── results/            # Auto-generated JSON & HTML reports (ignored by Git)


⚙️ Installation & Setup
1. Clone the Repository

git clone [https://github.com/asamullahesafzai/public-footprint-auditor.git](https://github.com/asamullahesafzai/public-footprint-auditor.git)
cd public-footprint-auditor

2. (Optional) Create a Virtual Environment
python -m venv venv

# Windows:
venv\Scripts\activate

# Kali Linux / macOS:
source venv/bin/activate


3. Install Dependencies

pip install -r requirements.txt


```bash
git add README.md
git commit -m "Add professional README.md"
git push
