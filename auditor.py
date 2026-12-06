import html
import json
import os
import re
import sys
import webbrowser
from datetime import datetime
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from PIL import Image
import requests

# ==========================================
 # PUBLIC FOOTPRINT AUDITOR v2.1
# Developer: ASAMULLAH ESAFZAI
# Authorized public & own-account analysis
# ==========================================

GREEN = "\033[92m"
CYAN = "\033[96m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULT_DIR = os.path.join(BASE_DIR, "results")
REPORT_JSON = os.path.join(RESULT_DIR, "intel_report.json")
REPORT_HTML = os.path.join(RESULT_DIR, "intel_report.html")

os.makedirs(RESULT_DIR, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "PublicFootprintAuditor/2.1 (Authorized Research)"
})


def banner():
    os.system("cls" if os.name == "nt" else "clear")

    print(
        GREEN
        + r"""
  ___ _   _ ____ _____
 |_ _| \ | / ___|_   _|
  | ||  \| \___ \ | |
  | || |\  |___) || |
 |___|_| \_|____/ |_|

    PUBLIC FOOTPRINT AUDITOR v2.1
    """
        + RESET
    )

    print(
        CYAN
        + """
    DEVELOPER : ASAMULLAH ESAFZAI
    PLATFORM  : WINDOWS / KALI LINUX
    LANGUAGE  : PYTHON 3
    """
        + RESET
    )

    print("-" * 48)


def load_results():
    if not os.path.isfile(REPORT_JSON):
        return []

    try:
        with open(REPORT_JSON, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            return loaded if isinstance(loaded, list) else []
    except (OSError, json.JSONDecodeError):
        return []


results = load_results()


def save_result(category, data):
    entry = {
        "category": category,
        "timestamp": datetime.now().isoformat(),
        "data": data,
    }

    results.append(entry)

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(GREEN + "\n[+] Result saved!" + RESET)


# ==========================================
# 1. USERNAME FOOTPRINT
# ==========================================


def username_hunter():
    username = input("\nEnter username: ").strip()

    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        print(RED + "Invalid username." + RESET)
        return

    websites = {
        "Instagram": f"https://www.instagram.com/{username}/",
        "GitHub": f"https://github.com/{username}",
        "Reddit": f"https://www.reddit.com/user/{username}/",
        "Pinterest": f"https://www.pinterest.com/{username}/",
        "TikTok": f"https://www.tiktok.com/@{username}",
        "YouTube": f"https://www.youtube.com/@{username}",
    }

    print(CYAN + "\n[+] Public profile search links\n" + RESET)

    for name, url in websites.items():
        print(f"{name}: {url}")

    save_result(
        "username_search", {"username": username, "search_links": websites}
    )


# ==========================================
# 2. PUBLIC PROFILE REFERENCE
# ==========================================


def profile_analyzer():
    username = input("\nPublic profile username: ").strip()

    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        print(RED + "Invalid username." + RESET)
        return

    profile_url = f"https://www.instagram.com/{username}/"

    print(CYAN + "\n[+] Public profile reference" + RESET)
    print("Username:", username)
    print("Profile URL:", profile_url)
    print(
        YELLOW
        + "\nNote: Instagram may require login or restrict automated access."
        + RESET
    )

    save_result(
        "profile_reference",
        {
            "username": username,
            "profile_url": profile_url,
            "status": "Not independently verified",
        },
    )

    if input("\nOpen profile in browser? (y/n): ").strip().lower() == "y":
        webbrowser.open(profile_url)


# ==========================================
# 3. AUTHORIZED WEBSITE CONTACT AUDITOR
# ==========================================


def contact_auditor():
    print(
        YELLOW
        + """
This module is only for websites you own
or have explicit permission to audit.

Do not use it to collect private personal
information about other people.
"""
        + RESET
    )

    consent = input("Do you have authorization? (yes/no): ").strip().lower()

    if consent != "yes":
        print(RED + "Authorization required." + RESET)
        return

    urls = input(
        "\nEnter authorized website URLs separated by commas:\n"
    ).split(",")

    if len(urls) > 5:
        print(RED + "Maximum 5 URLs per scan." + RESET)
        return

    email_pattern = re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    phone_pattern = re.compile(
        r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)\d{3,4}[\s.-]?\d{3,4}(?!\w)"
    )

    findings = []

    for raw_url in urls:
        url = raw_url.strip()
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            print(RED + f"Invalid URL: {url}" + RESET)
            continue

        try:
            response = session.get(
                url, timeout=10, allow_redirects=True, stream=True
            )
            response.raw.decode_content = True

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type.lower():
                print(YELLOW + f"Skipped non-HTML: {url}" + RESET)
                response.close()
                continue

            content = response.raw.read(1024 * 1024 + 1)
            response.close()

            if len(content) > 1024 * 1024:
                print(YELLOW + "Page too large; skipped." + RESET)
                continue

            soup = BeautifulSoup(content, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()

            text = soup.get_text(" ", strip=True)
            emails = sorted(set(email_pattern.findall(text)))
            phones = sorted(
                set(p.strip() for p in phone_pattern.findall(text))
            )

            item = {
                "url": url,
                "status_code": response.status_code,
                "emails": emails,
                "phone_candidates": phones,
            }

            findings.append(item)

            print(GREEN + f"\n[+] Scanned: {url}" + RESET)
            print("Status:", response.status_code)
            print("Emails:", emails)
            print("Phone candidates:", phones)

        except requests.RequestException as error:
            print(RED + f"Request failed: {error}" + RESET)

    save_result("authorized_contact_audit", findings)


# ==========================================
# 4. IMAGE METADATA ANALYZER
# ==========================================


def image_analyzer():
    path = input("\nEnter your image file path: ").strip().strip('"')

    if not os.path.isfile(path):
        print(RED + "Image not found." + RESET)
        return

    try:
        with Image.open(path) as img:
            info = {
                "filename": os.path.basename(path),
                "format": img.format,
                "width": img.width,
                "height": img.height,
                "mode": img.mode,
                "metadata": {},
            }

            exif = img.getexif()
            if exif:
                for tag_id, value in exif.items():
                    tag_name = Image.ExifTags.TAGS.get(tag_id, str(tag_id))
                    if tag_name == "GPSInfo" or tag_id == 34853:
                        continue

                    if isinstance(value, bytes):
                        value = value.decode("utf-8", errors="replace")

                    info["metadata"][tag_name] = str(value)

            print(GREEN + "\n[+] Image analysis complete" + RESET)
            print(json.dumps(info, indent=4))

            save_result("image_metadata", info)

    except (OSError, ValueError) as error:
        print(RED + f"Image error: {error}" + RESET)


# ==========================================
# 5. PRIVACY AUDITOR
# ==========================================


def privacy_auditor():
    print(CYAN + "\n    PERSONAL ACCOUNT PRIVACY CHECKLIST\n" + RESET)

    checks = [
        "Is two-factor authentication enabled?",
        "Is your email address private?",
        "Is your phone number private?",
        "Have you reviewed connected apps?",
        "Is your password unique?",
        "Have you checked login activity?",
    ]

    answers = {}

    for question in checks:
        answer = input(question + " (yes/no/unknown): ").strip().lower()
        answers[question] = answer

    save_result("privacy_audit", answers)
    print(GREEN + "\n[+] Privacy checklist saved." + RESET)


# ==========================================
# 6. OWN ACCOUNT EXPORT SUMMARY
# ==========================================


def own_export_summary():
    folder = (
        input("\nEnter path to your own exported data folder: ")
        .strip()
        .strip('"')
    )

    if not os.path.isdir(folder):
        print(RED + "Folder not found." + RESET)
        return

    json_files = []
    total_size = 0

    for root, _, files in os.walk(folder):
        for fname in files:
            if fname.lower().endswith(".json"):
                full_path = os.path.join(root, fname)
                try:
                    size = os.path.getsize(full_path)
                    total_size += size
                    json_files.append(os.path.relpath(full_path, folder))
                except OSError:
                    continue

    summary = {
        "folder": folder,
        "json_file_count": len(json_files),
        "total_json_bytes": total_size,
        "sample_files": json_files[:20],
    }

    print(GREEN + "\n[+] Export folder summary ready" + RESET)
    print("JSON files found:", len(json_files))
    print("Total JSON size (bytes):", total_size)

    save_result("own_export_summary", summary)


# ==========================================
# 7. REPORT GENERATOR
# ==========================================


def report_generator():
    data = results if results else load_results()

    if not data:
        print(YELLOW + "No results available." + RESET)
        return

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    rows = []
    for item in data:
        rows.append(
            "<h3>"
            + html.escape(str(item.get("category", "")))
            + "</h3>"
            "<pre>"
            + html.escape(
                json.dumps(item.get("data", {}), indent=2, ensure_ascii=False)
            )
            + "</pre>"
        )

    html_content = (
        """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Public Footprint Auditor Report</title>
<style>
body { background:#101820; color:#e5e7eb; font-family:Arial; padding:30px; }
h1,h3 { color:#32d583; }
pre { background:#1f2937; padding:15px; border-radius:8px; white-space:pre-wrap; }
</style>
</head>
<body>
<h1>PUBLIC FOOTPRINT AUDITOR v2.1</h1>
<h2>Developer: ASAMULLAH ESAFZAI</h2>
"""
        + "".join(rows)
        + """
</body>
</html>"""
    )

    with open(REPORT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(GREEN + "\n[+] JSON report generated!" + RESET)
    print(GREEN + "[+] HTML report generated!" + RESET)

    webbrowser.open(REPORT_HTML)


# ==========================================
# MAIN MENU
# ==========================================


def main():
    while True:
        banner()

        print(
            CYAN
            + """
    [01] Username Footprint Hunter
    [02] Public Profile Reference
    [03] Authorized Contact Auditor
    [04] Image Metadata Analyzer
    [05] Personal Privacy Auditor
    [06] Own Export Folder Summary
    [07] Generate HTML / JSON Report
    [08] Exit
        """
            + RESET
        )

        raw_choice = input("Select option: ").strip()
        choice = raw_choice.lstrip("0")

        if choice == "1":
            username_hunter()
        elif choice == "2":
            profile_analyzer()
        elif choice == "3":
            contact_auditor()
        elif choice == "4":
            image_analyzer()
        elif choice == "5":
            privacy_auditor()
        elif choice == "6":
            own_export_summary()
        elif choice == "7":
            report_generator()
        elif choice == "8":
            print(GREEN + "\nGoodbye ASAMULLAH ESAFZAI!" + RESET)
            break
        else:
            print(RED + "\nInvalid option!" + RESET)

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram stopped.")
        sys.exit(0)



