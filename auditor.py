import html
import ipaddress
import json
import os
import re
import socket
import sys
import tempfile
import webbrowser
from datetime import datetime
from urllib.parse import urljoin, urlparse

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

try:
    os.makedirs(RESULT_DIR, exist_ok=True)
except OSError as error:
    print(
        RED + f"[-] Could not create results folder: {error}" + RESET,
        file=sys.stderr,
    )

ALLOWED_SCHEMES = ("http", "https")
MAX_URLS = 5
MAX_REDIRECTS = 3
MAX_RESPONSE_BYTES = 1024 * 1024

session = requests.Session()
session.headers.update({
    "User-Agent": "PublicFootprintAuditor/2.1 (Authorized Research)"
})


class UnsafeURLError(ValueError):
    """Raised when a URL points outside the public internet."""


def _resolved_addresses(hostname, port):
    try:
        infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except socket.gaierror as error:
        raise UnsafeURLError(f"could not resolve host ({error})") from error

    addresses = [info[4][0] for info in infos if info[4]]
    if not addresses:
        raise UnsafeURLError("host has no usable address")
    return addresses


def _is_public_address(ip_text):
    try:
        ip = ipaddress.ip_address(ip_text.split("%", 1)[0])
    except ValueError:
        return False

    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def validate_public_url(url):
    """Reject URLs that resolve to loopback, private, or reserved ranges."""
    parsed = urlparse(url)

    if parsed.scheme not in ALLOWED_SCHEMES or not parsed.hostname:
        raise UnsafeURLError("URL must start with http:// or https://")

    if parsed.username or parsed.password:
        raise UnsafeURLError("URLs with embedded credentials are not allowed")

    try:
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError as error:
        raise UnsafeURLError(f"invalid port ({error})") from error

    for address in _resolved_addresses(parsed.hostname, port):
        if not _is_public_address(address):
            raise UnsafeURLError(
                f"host reaches a non-public address ({address})"
            )

    return parsed


def fetch_public_url(url):
    """Fetch a URL while re-checking every redirect hop against SSRF rules."""
    current = url

    for hop in range(MAX_REDIRECTS + 1):
        validate_public_url(current)

        response = session.get(
            current, timeout=10, allow_redirects=False, stream=True
        )

        if not response.is_redirect:
            return response, current

        location = response.headers.get("Location")
        response.close()

        if not location:
            raise UnsafeURLError("redirect without a Location header")

        if hop >= MAX_REDIRECTS:
            raise UnsafeURLError("too many redirects")

        current = urljoin(current, location)

    raise UnsafeURLError("too many redirects")


def _atomic_write(path, text):
    """Write text to path atomically through a temp file in the same folder."""
    directory = os.path.dirname(os.path.abspath(path))
    tmp_path = None

    try:
        os.makedirs(directory, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(
            dir=directory, prefix=".tmp-", suffix=".part"
        )
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())

        os.replace(tmp_path, path)
        tmp_path = None
        return True

    except (OSError, ValueError) as error:
        print(
            RED + f"[-] Could not write {path}: {error}" + RESET,
            file=sys.stderr,
        )
        return False

    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def banner():
    if sys.stdout.isatty():
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()

    print(
        GREEN
        + r"""
    +-----------------------------------------------+
    |       PUBLIC FOOTPRINT AUDITOR  v2.1          |
    +-----------------------------------------------+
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

    if _atomic_write(REPORT_JSON, json.dumps(results, indent=4, ensure_ascii=False)):
        print(GREEN + "\n[+] Result saved!" + RESET)
    else:
        print(
            YELLOW + "[-] Result kept in memory only." + RESET,
            file=sys.stderr,
        )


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
    username = input("\nInstagram username: ").strip()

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

    raw_input = input(
        "\nEnter authorized website URLs separated by commas:\n"
    )
    urls = [item.strip() for item in raw_input.split(",") if item.strip()]

    if not urls:
        print(RED + "No URLs provided." + RESET)
        return

    if len(urls) > MAX_URLS:
        print(RED + f"Maximum {MAX_URLS} URLs per scan." + RESET)
        return

    email_pattern = re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    phone_pattern = re.compile(
        r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)\d{3,4}[\s.-]?\d{3,4}(?!\w)"
    )

    findings = []

    for url in urls:
        parsed = urlparse(url)

        if parsed.scheme not in ALLOWED_SCHEMES or not parsed.hostname:
            print(RED + f"Invalid URL: {url}" + RESET)
            continue

        try:
            response, final_url = fetch_public_url(url)
        except UnsafeURLError as error:
            print(RED + f"Blocked {url}: {error}" + RESET)
            continue
        except requests.RequestException as error:
            print(RED + f"Request failed: {error}" + RESET)
            continue

        try:
            response.raw.decode_content = True

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type.lower():
                print(YELLOW + f"Skipped non-HTML: {final_url}" + RESET)
                continue

            content = response.raw.read(MAX_RESPONSE_BYTES + 1)
            status_code = response.status_code

            if len(content) > MAX_RESPONSE_BYTES:
                print(YELLOW + "Page too large; skipped." + RESET)
                continue
        finally:
            response.close()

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
            "final_url": final_url,
            "status_code": status_code,
            "emails": emails,
            "phone_candidates": phones,
        }

        findings.append(item)

        print(GREEN + f"\n[+] Scanned: {final_url}" + RESET)
        print("Status:", status_code)
        print("Emails:", emails)
        print("Phone candidates:", phones)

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

    root_dir = os.path.realpath(folder)
    json_files = []
    total_size = 0

    for root, dirs, files in os.walk(root_dir, followlinks=False):
        dirs[:] = [
            name
            for name in dirs
            if not os.path.islink(os.path.join(root, name))
        ]

        for fname in files:
            if not fname.lower().endswith(".json"):
                continue

            full_path = os.path.join(root, fname)

            if os.path.islink(full_path):
                continue

            try:
                real_path = os.path.realpath(full_path)
                if os.path.commonpath([root_dir, real_path]) != root_dir:
                    continue

                size = os.path.getsize(real_path)
                total_size += size
                json_files.append(os.path.relpath(real_path, root_dir))
            except (OSError, ValueError):
                continue

    summary = {
        "folder": root_dir,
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

    json_ok = _atomic_write(
        REPORT_JSON, json.dumps(data, indent=4, ensure_ascii=False)
    )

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

    html_ok = _atomic_write(REPORT_HTML, html_content)

    if json_ok:
        print(GREEN + "\n[+] JSON report generated!" + RESET)

    if html_ok:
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