# Public Footprint Auditor

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Kali%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

**Public Footprint Auditor** is a lightweight command-line Python utility for authorized public-profile footprint checks, permission-based website contact auditing, non-GPS image EXIF inspection, personal privacy checklists, and local export-folder summaries.

## Developer
- **Author:** Asamullah Esafzai
- **GitHub:** [@asamullahesafzai](https://github.com/asamullahesafzai)
- **Repository:** [public-footprint-auditor](https://github.com/asamullahesafzai/public-footprint-auditor)

## Key Features

| Module | Description |
| :--- | :--- |
| **[1] Username Footprint Hunter** | Generates direct public profile URLs across common platforms (Instagram, GitHub, Reddit, Pinterest, TikTok, YouTube). |
| **[2] Public Profile Reference** | Validates username syntax and provides a quick public profile reference link with optional browser launch. |
| **[3] Authorized Contact Auditor** | Scans up to 5 explicitly authorized HTML pages for public email addresses and phone-number candidates (with size/timeout safeguards). |
| **[4] Image Metadata Analyzer** | Extracts image dimensions, format, mode, and non-GPS EXIF metadata (GPS fields are excluded). |
| **[5] Personal Privacy Auditor** | Interactive security/privacy checklist covering 2FA, password hygiene, login activity, and connected apps. |
| **[6] Own Export Folder Summary** | Scans a locally downloaded account export folder and summarizes JSON file counts and total size. |
| **[7] HTML & JSON Report Generator** | Writes session findings to `results/intel_report.json` and `results/intel_report.html`. |

## Project Structure

```text
public-footprint-auditor/
├── auditor.py          # Main CLI application
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
├── .gitignore          # Excludes local reports/cache files
└── results/            # Generated reports (local)
```

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/asamullahesafzai/public-footprint-auditor.git
   cd public-footprint-auditor
   ```

2. **(Optional) Create a virtual environment**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python auditor.py
```

Then choose a module from the menu.

## Notes / Safety
- Use only on accounts/data you own or have explicit permission to analyze.
- The contact auditor is for **authorized** websites only and extracts only publicly visible contact strings; phone matches are heuristic "candidates".
- The image analyzer intentionally skips GPS/location fields.

## License
MIT. See `LICENSE`.
