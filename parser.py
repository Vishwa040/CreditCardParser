import pdfplumber
import os
import pandas as pd
import json

providers = {
    "Chase": ["Chase", "Payment Due Date", "Total Balance", "Account Number"],
    "Citi": ["Citi", "Payment Due", "Balance", "Card Number"],
    "Amex": ["American Express", "Payment Due Date", "Current Balance", "Card Number"],
    "CapitalOne": ["Capital One", "Payment Due Date", "Balance", "Card Number"],
    "Discover": ["Discover", "Payment Due", "Balance", "Account Number"]
}

def extract_data(text, provider):
    data = {}
    lines = text.split('\n')
    for line in lines:
        if "Payment Due" in line:
            data['payment_due_date'] = line.split(":")[-1].strip()
        if "Balance" in line:
            parts = line.split("$")
            if len(parts) > 1:
                data['total_balance'] = parts[-1].strip()
        if "Account Number" in line or "Card Number" in line:
            numbers = [s for s in line.split() if s.isdigit() or (len(s)==4 and s.isdigit())]
            if numbers:
                data['card_last4'] = numbers[-1]
        if "Billing Cycle" in line or "Statement Period" in line:
            data['billing_cycle'] = line.split(":")[-1].strip()
    transactions = [line for line in lines if "$" in line and len(line.split()) > 2]
    data['num_transactions'] = len(transactions)
    return data

def parse_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        full_text = ""
        for page in pdf.pages:
            full_text += page.extract_text() + "\n"
    detected_provider = None
    for prov in providers.keys():
        if prov in full_text:
            detected_provider = prov
            break
    if not detected_provider:
        detected_provider = "Unknown"
    parsed_data = extract_data(full_text, detected_provider)
    parsed_data['provider'] = detected_provider
    return parsed_data

def main():
    pdf_folder = "./pdfs"
    output_csv = "./outputs/parsed_data.csv"
    output_json = "./outputs/parsed_data.json"
    os.makedirs("./outputs", exist_ok=True)
    all_data = []
    for filename in os.listdir(pdf_folder):
        if filename.endswith(".pdf"):
            path = os.path.join(pdf_folder, filename)
            print(f"Parsing {filename}...")
            data = parse_pdf(path)
            data['file'] = filename
            all_data.append(data)
    df = pd.DataFrame(all_data)
    df.to_csv(output_csv, index=False)

    with open(output_json, 'w') as json_file:
        json.dump(all_data, json_file, indent=4)

    print(f"Data saved as {output_csv} and {output_json}")

if __name__ == "__main__":
    main()
