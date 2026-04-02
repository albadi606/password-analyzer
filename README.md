# Password Analyzer

This is a password analyzer that uses the **Have I Been Pwned API** to check whether your password has been leaked or exposed in any data breaches.

In addition to that, it can generate strong and secure passwords for users. The tool also provides useful security tips to help protect your accounts and reduce the risk of future compromises.

Overall, this application is designed to improve user awareness and promote better password security practices.

## Features

- **Password Strength Analysis** — Evaluates password strength based on length, character variety, patterns, and entropy
- **Breach Detection** — Checks passwords against known data breaches using the Have I Been Pwned API (k-Anonymity model)
- **Crack Time Estimation** — Estimates how long it would take to crack your password using modern hardware
- **Password Generator** — Generates cryptographically secure random passwords
- **Passphrase Generator** — Creates memorable yet secure passphrases

## Demo

![Password Analyzer Demo](password%20analyzer%20demo/password_analyzer.png)

## Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript, Bootstrap 5
- **API:** Have I Been Pwned (Pwned Passwords)

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Security

- Passwords are never stored or transmitted in plain text
- The Have I Been Pwned API uses k-Anonymity — only the first 5 characters of the SHA-1 hash are sent, so your full password is never exposed
