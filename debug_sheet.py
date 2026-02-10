import gspread
from google.oauth2.service_account import Credentials

# 1. Setup
scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file("credentials.json", scopes=scopes)
client = gspread.authorize(creds)

# 2. Open Sheet
# REPLACE THIS with your exact sheet name
sheet_name = "AI_bot_data" 
worksheet = client.open(sheet_name).sheet1

# 3. Print the raw header row
print("--- WHAT THE BOT SEES IN ROW 1 ---")
headers = worksheet.row_values(1)
print(headers)

# 4. Check for duplicates
seen = set()
duplicates = [x for x in headers if x in seen or seen.add(x)]

if duplicates:
    print("\n❌ CRITICAL ERROR FOUND:")
    print(f"I found these duplicate names: {duplicates}")
    if '' in duplicates:
        print("   (The '' means you have multiple empty columns!)")
else:
    print("\n✅ Row 1 looks perfect! Try running main.py again.")