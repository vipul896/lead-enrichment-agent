# AI Lead Enrichment Agent

A Python-based AI agent that automates lead enrichment by scraping company websites and using Google's Gemini Pro AI to generate summaries and competitive analysis.

## Features

- **Automated Research**: Searches for company websites based on names from a Google Sheet.
- **Content Scraping**: Extracts text content from company homepages.
- **AI Analysis**: Uses Gemini Pro to generate:
    - 1-sentence company summary.
    - Top 2 direct competitors.
    - Estimated win rate against competitors.
    - High-intent research topics for leadership.
- **Google Sheets Integration**: Reads leads from and writes analysis back to Google Sheets.

## Prerequisites

Before running the bot, ensure you have the following:

1.  **Python 3.8+** installed.
2.  **Google Cloud Project** with the Google Sheets API and Google Drive API enabled.
3.  **Service Account Credentials** (`credentials.json`) for the Google Cloud project.
4.  **Google Gemini API Key** (Get it from [Google AI Studio](https://aistudio.google.com/)).

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/My_AI_bot.git
    cd My_AI_bot
    ```

2.  **Create and activate a virtual environment (optional but recommended):**
    ```bash
    python -m venv .venv
    # On Windows:
    .venv\Scripts\activate
    # On macOS/Linux:
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Setup Credentials:**
    - Place your Google Service Account key file in the project root and rename it to `credentials.json`.
    - **Important**: Do not share or commit this file! It is added to `.gitignore` to prevent accidental uploads.

## Usage

1.  **Prepare your Google Sheet:**
    - Create a Google Sheet named `AI_bot_data` (or update `SHEET_NAME` in `main.py`).
    - Ensure the headers include: `Lead name`, `Company name`, `Email`, `LinkedIn URL`, `Company summary`, `Competitor 1`, `Competitor 2`, `Status`.
    - Share the sheet with the email address found in your `credentials.json` file.

2.  **Run the Agent:**
    ```bash
    python main.py
    ```
    - The script will ask you to enter your Gemini API Key.
    - Alternatively, set the `GEMINI_API_KEY` environment variable.

## Adding New Variables

If you want the AI to extract more information (e.g., "CEO Name", "Funding Stage"), follow these steps:

1.  **Update `main.py` - `analyze_company_with_gemini` function:**
    -   Add your new variable to the prompt's JSON structure:
        ```python
        # Inside the prompt string:
        "new_variable_name": "Description of what you want (e.g., 'Name of the CEO')",
        ```

2.  **Update `main.py` - `main` function:**
    -   Find the section where the sheet is updated (starts around line 180).
    -   Add a new line to write the data to a specific column:
        ```python
        # Example: Writing to Column 11 (Column K)
        sheet.update_cell(i+2, 11, analysis_result.get("new_variable_name", "N/A"))
        ```

3.  **Update Google Sheet Header:**
    -   Add a header for your new variable in the corresponding column (e.g., Column K) so you know what the data is.

## Project Structure

- `main.py`: Core logic for the agent (scraping, AI analysis, sheet updates).
- `check_models.py`: Utility script to list available Gemini models.
- `requirements.txt`: Python package dependencies.
- `.gitignore`: Specifies files to be ignored by Git (e.g., credentials, virtual env).

## Security Note

- Never commit `credentials.json` or your API keys to GitHub.
- This project uses `.gitignore` to prevent accidental uploads of sensitive files.

## License

[MIT](https://choosealicense.com/licenses/mit/)
