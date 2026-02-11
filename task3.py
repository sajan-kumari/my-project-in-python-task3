import re
from collections import Counter
from datetime import datetime
import csv
import argparse
import os

# ---------------- CONFIG ----------------

EMAIL_REGEX = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
DEFAULT_OUTPUT_DIR = "output"


# ---------------- CORE FUNCTIONS ----------------

def load_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print("❌ File not found.")
        return None


def extract_emails(text):
    return re.findall(EMAIL_REGEX, text)


def clean_emails(emails):
    return sorted({e.lower() for e in emails})


def is_valid_email(email):
    return re.fullmatch(EMAIL_REGEX, email) is not None


def separate_by_domain(emails):
    domain_map = {}
    for email in emails:
        domain = email.split("@")[1]
        domain_map.setdefault(domain, []).append(email)
    return domain_map


def ensure_dir(folder):
    if not os.path.exists(folder):
        os.makedirs(folder)


def save_emails_txt(emails, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for e in emails:
            f.write(e + "\n")


def save_csv(emails, filename):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["email", "domain"])
        for e in emails:
            writer.writerow([e, e.split("@")[1]])


def save_domain_files(domain_map, folder):
    for domain, emails in domain_map.items():
        safe_name = domain.replace(".", "_")
        file_name = os.path.join(folder, f"{safe_name}.txt")

        with open(file_name, "w", encoding="utf-8") as f:
            for e in emails:
                f.write(e + "\n")


def save_report(raw_count, clean_emails_list, domain_map, filename):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("Email Extraction Report\n")
        f.write("-----------------------\n")
        f.write(f"Date: {datetime.now()}\n\n")
        f.write(f"Total raw emails found : {raw_count}\n")
        f.write(f"Unique valid emails    : {len(clean_emails_list)}\n\n")

        f.write("Domain wise count:\n")
        for domain, emails in sorted(domain_map.items()):
            f.write(f"{domain} : {len(emails)}\n")


def save_log(folder, message):
    log_file = os.path.join(folder, "run.log")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} - {message}\n")


# ---------------- FILTER ----------------

def filter_domains(domain_map, only_domain):
    if not only_domain:
        return domain_map

    filtered = {}
    for d, emails in domain_map.items():
        if d.lower() == only_domain.lower():
            filtered[d] = emails
    return filtered


# ---------------- MAIN PIPELINE ----------------

def run_pipeline(input_file, output_dir, only_domain):

    print("🔄 Loading file...")
    text = load_file(input_file)
    if text is None:
        print("❌ Stopping program.")
        return

    ensure_dir(output_dir)

    print("🔍 Extracting emails...")
    raw_emails = extract_emails(text)

    print("🧹 Cleaning & validating emails...")
    validated = [e for e in raw_emails if is_valid_email(e)]
    cleaned = clean_emails(validated)

    domain_map = separate_by_domain(cleaned)
    domain_map = filter_domains(domain_map, only_domain)

    print("💾 Saving outputs...")

    save_emails_txt(
        [e for emails in domain_map.values() for e in emails],
        os.path.join(output_dir, "emails.txt")
    )

    save_csv(
        [e for emails in domain_map.values() for e in emails],
        os.path.join(output_dir, "emails.csv")
    )

    save_domain_files(domain_map, output_dir)

    save_report(
        len(raw_emails),
        [e for emails in domain_map.values() for e in emails],
        domain_map,
        os.path.join(output_dir, "report.txt")
    )

    save_log(output_dir, "Extraction completed successfully")

    print("\n✅ Email extraction completed")
    print("📂 Output folder:", output_dir)

    print("\n📊 Top 3 domains:")
    counter = Counter({d: len(v) for d, v in domain_map.items()})
    for d, c in counter.most_common(3):
        print(d, "-", c)


# ---------------- CLI ----------------

def main():

    parser = argparse.ArgumentParser(
        description="Professional Email Extraction & Analysis Tool"
    )

    parser.add_argument(
        "input_file",
        help="Input text file to scan"
    )

    parser.add_argument(
        "--out",
        default=DEFAULT_OUTPUT_DIR,
        help="Output folder (default: output)"
    )

    parser.add_argument(
        "--domain",
        help="Extract only one specific domain (example: gmail.com)"
    )

    args = parser.parse_args()

    run_pipeline(
        args.input_file,
        args.out,
        args.domain
    )


if __name__ == "__main__":
    main()
