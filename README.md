# LinkedIn Automation Bot

A suite of three Selenium bots that automate LinkedIn job searching, connection requests, and messaging.

## Project Structure

```
LinkedIn-Job-Bot/
├── get_jobs.py              # Bot 1: Scrapes job listings into CSV
├── constants.py             # Constants for Job Bot
├── Connections_Bot/
│   ├── add_connections.py   # Bot 2: Sends connection requests to people at target companies
│   └── constants.py         # Constants for Connections Bot
├── Message_Bot/
│   ├── send_message.py      # Bot 3: Sends referral messages to accepted connections
│   └── constants.py         # Constants for Message Bot
├── outputs/                 # Job search CSV results (gitignored)
├── my_data.example.json     # Template for credentials and config
├── requirements.txt
└── README.md
```

## Setup

1. Clone this repository

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the [ChromeDriver](https://chromedriver.chromium.org/downloads) matching your Chrome version.

4. Copy the example config and fill in your details:
   ```bash
   cp my_data.example.json my_data.json
   ```
   Edit `my_data.json` with your LinkedIn credentials, job preferences, ChromeDriver path, name, resume path, and message template.

## Usage

### Bot 1: Job Scraper
Searches LinkedIn for jobs matching your criteria and saves results to a CSV in `outputs/`.

```bash
python get_jobs.py
```

### Bot 2: Connection Bot
Reads the job CSV and sends connection requests to people at the listed companies.

```bash
cd Connections_Bot
python add_connections.py
```

### Bot 3: Message Bot
Sends referral request messages (with your resume attached) to accepted connections.

```bash
cd Message_Bot
python send_message.py
```

## Configuration

All bots read from the root `my_data.json`. See `my_data.example.json` for the required fields:

| Field | Description |
|-------|-------------|
| `Email` | LinkedIn login email |
| `Password` | LinkedIn password |
| `Job Title` | Role to search for (e.g. "Software Engineer") |
| `Job Location` | List of locations (e.g. ["United States"]) |
| `Required Keyword` | Keyword filter for job titles |
| `Driver Path` | Path to your ChromeDriver binary |
| `Name` | Your name (used in messages) |
| `Resume Path` | Path to your resume PDF |
| `Message Template` | Message body for referral requests |

## License

[MIT](https://choosealicense.com/licenses/mit/)
