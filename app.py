from flask import Flask, render_template, request, jsonify
import math
import re
import hashlib
import requests
import secrets
import string

app = Flask(__name__)

def calculate_entropy(password):
    """Calculate Shannon entropy of the password."""
    if not password:
        return 0.0
    charset_size = 0
    if re.search(r"[a-z]", password):
        charset_size += 26
    if re.search(r"[A-Z]", password):
        charset_size += 26
    if re.search(r"[0-9]", password):
        charset_size += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        charset_size += 32
    entropy = len(password) * math.log2(charset_size) if charset_size > 0 else 0
    return entropy

def estimate_crack_time(entropy):
    """Estimate time to crack password using modern GPU."""
    guesses_per_second = 10**12
    total_guesses = 2**(entropy - 1)
    seconds = total_guesses / guesses_per_second
    
    if seconds < 1:
        return "Instantly"
    elif seconds < 60:
        return f"{seconds:.2f} seconds"
    elif seconds < 3600:
        return f"{seconds/60:.2f} minutes"
    elif seconds < 86400:
        return f"{seconds/3600:.2f} hours"
    elif seconds < 31536000:
        return f"{seconds/86400:.2f} days"
    elif seconds < 31536000000:
        return f"{seconds/31536000:.1f} years"
    else:
        return "Centuries"

def check_password_strength(password):
    """Evaluate password strength."""
    feedback = []
    score = 0
    
    # Length check
    length = len(password)
    if length < 8:
        feedback.append({"type": "error", "message": "Password is too short. Use at least 8 characters."})
        score -= 2
    elif length >= 16:
        score += 3
        feedback.append({"type": "success", "message": "Excellent length!"})
    elif length >= 12:
        score += 2
        feedback.append({"type": "success", "message": "Good length."})
    else:
        score += 1
        feedback.append({"type": "warning", "message": "Consider using 12+ characters for better security."})
    
    # Character variety checks
    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append({"type": "error", "message": "Add lowercase letters for better strength."})
    
    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append({"type": "error", "message": "Add uppercase letters for better strength."})
    
    if re.search(r"[0-9]", password):
        score += 1
    else:
        feedback.append({"type": "error", "message": "Add numbers for better strength."})
    
    if re.search(r"[^a-zA-Z0-9]", password):
        score += 1
    else:
        feedback.append({"type": "error", "message": "Add special characters for better strength."})
    
    # Advanced pattern checks
    if re.search(r"(.)\1{2,}", password):
        feedback.append({"type": "warning", "message": "Avoid repeating characters."})
        score -= 1
    
    if re.search(r"(012|123|234|345|456|567|678|789|890|abc|bcd|cde|def)", password.lower()):
        feedback.append({"type": "warning", "message": "Avoid sequential characters."})
        score -= 1
    
    if re.search(r"(qwerty|asdf|zxcv|1234|password|admin|user|login|welcome)", password.lower()):
        feedback.append({"type": "error", "message": "Avoid common keyboard patterns and words."})
        score -= 2
    
    if re.search(r"\b(19|20)\d{2}\b", password):
        feedback.append({"type": "warning", "message": "Avoid using years or dates."})
        score -= 1
    
    if re.search(r"[a-z][A-Z]|[A-Z][a-z]", password):
        score += 1
        feedback.append({"type": "success", "message": "Good use of mixed case!"})
    
    # Rating
    if score >= 7:
        rating = "Very Strong"
        color = "success"
    elif score >= 5:
        rating = "Strong"
        color = "success"
    elif score >= 3:
        rating = "Moderate"
        color = "warning"
    elif score >= 1:
        rating = "Weak"
        color = "danger"
    else:
        rating = "Very Weak"
        color = "danger"
    
    return rating, feedback, score, color

def check_breached_password(password):
    """Check if password has been found in data breaches."""
    try:
        sha1_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        hash_prefix = sha1_hash[:5]
        hash_suffix = sha1_hash[5:]
        
        url = f"https://api.pwnedpasswords.com/range/{hash_prefix}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            hashes = response.text.splitlines()
            for line in hashes:
                hash_part, count = line.split(':')
                if hash_part == hash_suffix:
                    return True, int(count)
            return False, 0
        else:
            return None, f"API request failed with status code: {response.status_code}"
    
    except requests.RequestException:
        return None, "Network error occurred"
    except Exception as e:
        return None, f"Error checking breach status: {str(e)}"

def generate_strong_password(length=16, include_symbols=True):
    """Generate a cryptographically secure random password."""
    lowercase = string.ascii_lowercase
    uppercase = string.ascii_uppercase
    digits = string.digits
    symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?" if include_symbols else ""
    
    password = [
        secrets.choice(lowercase),
        secrets.choice(uppercase),
        secrets.choice(digits)
    ]
    
    if include_symbols:
        password.append(secrets.choice(symbols))
    
    all_chars = lowercase + uppercase + digits + symbols
    for _ in range(length - len(password)):
        password.append(secrets.choice(all_chars))
    
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)

def generate_passphrase(word_count=4):
    """Generate a memorable passphrase."""
    words = [
        "apple", "river", "mountain", "sunset", "ocean", "forest", "bridge", "castle",
        "garden", "thunder", "crystal", "shadow", "phoenix", "dragon", "wizard", "knight",
        "harmony", "melody", "symphony", "rhythm", "canvas", "palette", "sculpture", "mosaic",
        "voyage", "compass", "anchor", "lighthouse", "treasure", "adventure", "discovery", "journey"
    ]
    
    selected_words = [secrets.choice(words) for _ in range(word_count)]
    passphrase_words = []
    for word in selected_words:
        if secrets.randbelow(2):
            word = word.capitalize()
        passphrase_words.append(word)
    
    passphrase = '-'.join(passphrase_words) + str(secrets.randbelow(1000))
    return passphrase

@app.route('/')
def index():
    """Main page route."""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_password():
    """Analyze password strength and check for breaches."""
    data = request.get_json()
    password = data.get('password', '')
    
    if not password:
        return jsonify({'error': 'Password is required'})
    
    # Analyze password
    rating, feedback, score, color = check_password_strength(password)
    entropy = calculate_entropy(password)
    crack_time = estimate_crack_time(entropy)
    
    # Check for breaches
    is_breached, breach_info = check_breached_password(password)
    
    breach_status = {
        'checked': True,
        'is_breached': is_breached,
        'count': breach_info if isinstance(breach_info, int) else 0,
        'error': breach_info if is_breached is None else None
    }
    
    return jsonify({
        'rating': rating,
        'color': color,
        'score': score,
        'max_score': 8,
        'length': len(password),
        'entropy': round(entropy, 1),
        'crack_time': crack_time,
        'feedback': feedback,
        'breach_status': breach_status
    })

@app.route('/generate', methods=['POST'])
def generate_password_route():
    """Generate a new password or passphrase."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400

        generation_type = data.get('type', 'password')

        if generation_type == 'password':
            try:
                length = int(data.get('length', 16))
            except (ValueError, TypeError):
                length = 16
            length = max(8, min(32, length))

            include_symbols = data.get('include_symbols', True)
            if isinstance(include_symbols, str):
                include_symbols = include_symbols.lower() in ('true', '1', 'yes')

            password = generate_strong_password(length, include_symbols)
        else:
            try:
                word_count = int(data.get('word_count', 4))
            except (ValueError, TypeError):
                word_count = 4
            word_count = max(3, min(8, word_count))
            password = generate_passphrase(word_count)

        return jsonify({'password': password})

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)