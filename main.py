
import time
import json
import requests
from bs4 import BeautifulSoup
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from googlesearch import search
import google.generativeai as genai

# --- Configuration ---
SHEET_NAME = "AI_bot_data"
CREDENTIALS_FILE = "credentials.json"
GEMINI_MODEL_NAME = "gemini-2.5-flash"

# --- Authentication ---
def authenticate_google_sheets():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
        client = gspread.authorize(creds)
        sheet = client.open(SHEET_NAME).sheet1
        return sheet
    except Exception as e:
        print(f"Error authenticating with Google Sheets: {e}")
        exit(1)

# --- Agentic Functions ---

def find_company_website(company_name):
    query = f"{company_name} official site"
    try:
        # Stop after 1 result to save time/calls
        for url in search(query, num_results=1):
            return url
    except Exception as e:
        print(f"  Error searching for {company_name}: {e}")
        return None
    return None

def scrape_website_content(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Raise error for 403/404
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Get text from paragraphs to be safe
        text = ' '.join([p.get_text() for p in soup.find_all('p')])
        
        # Truncate if too long (Gemini has a limit, though large)
        if len(text) > 10000:
            text = text[:10000]
            
        return text
    except Exception as e:
        print(f"  Error scraping {url}: {e}")
        return None

def analyze_company_with_gemini(text_data, company_name):
    prompt = f"""
    Analyze this company data: {text_data}
    Company Name: {company_name}

    Return a valid JSON object with exactly these keys:
    {{
        "company_summary": "A 1-sentence summary of what they do",
        "competitor_1": "Name of a direct competitor",
        "competitor_2": "Name of another direct competitor",
        "competitor_1_win_rate": "Estimate a win rate against Competitor 1 (e.g., '40%' or 'Unknown')",
        "high_intent_topic": "One specific topic this company's leadership is likely researching right now (e.g., 'AI automation', 'Cost reduction', 'Remote work security')"
    }}
    """
    
    try:
        model = genai.GenerativeModel(GEMINI_MODEL_NAME)
        response = model.generate_content(prompt)
        
        # Clean up response to ensure valid JSON (remove markdown code blocks if present)
        response_text = response.text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        return json.loads(response_text)
    except Exception as e:
        print(f"  Error with Gemini API: {e}")
        # Return fallback/empty data
        return {
            "company_summary": "Could not generate summary",
            "competitor_1": "N/A",
            "competitor_2": "N/A"
        }

# --- Main Logic ---

def main():
    print("--- Lead Enrichment Agent Starting ---")
    
    # Get Gemini API Key
    api_key = input("Enter your Gemini API Key: ").strip()
    if not api_key:
        print("API Key required!")
        return
        
    genai.configure(api_key=api_key)

    # Connect to Sheet
    print(f"Connecting to Google Sheet '{SHEET_NAME}'...")
    sheet = authenticate_google_sheets()
    
    # Get all records
    try:
        records = sheet.get_all_records()
    except Exception as e:
         print(f"Error reading sheet: {e}")
         return

    print(f"Found {len(records)} rows. Processing...")

    # Iterate through rows
    # Note: gspread rows are 1-indexed. Header is row 1. Data starts row 2.
    # enumerate starts at 0, so row_index in sheet is i + 2
    
    for i, row in enumerate(records):
        status = row.get("Status", "")
        
        if status == "Done" or status == "AI-Guess":
            continue
            
        company_name = row.get("Company name", "")
        lead_name = row.get("Lead name", "")
        
        print(f"\nProcessing Row {i+2}: {company_name} ({lead_name})")
        
        # Step A: Find Website
        website_url = find_company_website(company_name)
        scrape_status = "Scraped"
        scraped_text = ""
        
        if website_url:
            print(f"  Found URL: {website_url}")
            # Step B: Scrape Content
            scraped_text = scrape_website_content(website_url)
            
            if not scraped_text:
                print("  Scraping failed (403/404 or empty). Switching to AI-Guess mode.")
                scrape_status = "AI-Guess"
                scraped_text = f"Company Name: {company_name} (Website unreachable)"
        else:
            print("  No URL found. Switching to AI-Guess mode.")
            scrape_status = "AI-Guess"
            scraped_text = f"Company Name: {company_name} (No URL found)"

        # Step C: AI Analysis
        print("  Analyzing with Gemini Pro...")
        analysis_result = analyze_company_with_gemini(scraped_text, company_name)
        
        # Step D: Update Sheet
        # Column mapping:
        # Company summary (Col E?), Competitor 1 (Col F?), Competitor 2 (Col G?), Status (Col H?)
        # Since user headers are specific, let's find column indices by name or hardcode based on standard layout.
        # User list: Lead name, Company name, Email, LinkedIn URL, Company summary, Competitor 1, Competitor 2, Status
        # Col A: Lead name
        # Col B: Company name
        # Col C: Email
        # Col D: LinkedIn URL
        # Col E: Company summary
        # Col F: Competitor 1
        # Col G: Competitor 2
        # Col H: Status
        
        # Updating cells. Row is i+2
        try:
            # 1. Write the standard info (Cols 5, 6, 7)
            sheet.update_cell(i+2, 5, analysis_result.get("company_summary", ""))
            sheet.update_cell(i+2, 6, analysis_result.get("competitor_1", ""))
            sheet.update_cell(i+2, 7, analysis_result.get("competitor_2", ""))
            
            # 2. Write the NEW variables (Cols 9 and 10)
            # Make sure you have headers in Column I and J!
            sheet.update_cell(i+2, 9, analysis_result.get("competitor_1_win_rate", "N/A"))
            sheet.update_cell(i+2, 10, analysis_result.get("high_intent_topic", "N/A"))

            # 3. Write Status (Col 8)
            final_status = "Done" if scrape_status == "Scraped" else "AI-Guess"
            sheet.update_cell(i+2, 8, final_status)
            print(f"  Updated sheet. Status: {final_status}")
            
        except Exception as e:
            print(f"  Error updating sheet: {e}")

        # Rate Limiting
        print("  Sleeping for 2 seconds...")
        time.sleep(2)

    print("\n--- Processing Complete ---")

if __name__ == "__main__":
    main()
