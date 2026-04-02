document.addEventListener('DOMContentLoaded', function() {
    // Navigation
    const navLinks = document.querySelectorAll('.nav-link');
    const sections = document.querySelectorAll('.section');

    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            navLinks.forEach(l => l.classList.remove('active'));
            sections.forEach(s => s.classList.remove('active'));
            this.classList.add('active');
            document.getElementById(this.getAttribute('data-section')).classList.add('active');
        });
    });

    // Password visibility toggle
    const togglePassword = document.getElementById('togglePassword');
    const passwordInput = document.getElementById('passwordInput');

    if (togglePassword && passwordInput) {
        togglePassword.addEventListener('click', function() {
            const type = passwordInput.type === 'password' ? 'text' : 'password';
            passwordInput.type = type;
            const icon = this.querySelector('i');
            icon.classList.toggle('fa-eye');
            icon.classList.toggle('fa-eye-slash');
        });
    }

    // Password analysis
    const analyzeBtn = document.getElementById('analyzeBtn');
    const analysisResults = document.getElementById('analysisResults');

    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', function() {
            const password = passwordInput.value.trim();
            if (!password) {
                alert('Please enter a password to analyze');
                return;
            }

            this.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Analyzing...';
            this.disabled = true;

            const breachStatus = document.getElementById('breachStatus');
            breachStatus.innerHTML = '<div class="spinner-border spinner-border-sm"></div><span class="ms-2">Checking breaches...</span>';
            breachStatus.className = 'breach-status';

            fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ password })
            })
            .then(r => r.json())
            .then(data => {
                displayResults(data);
                analysisResults.style.display = 'block';
                analysisResults.scrollIntoView({ behavior: 'smooth' });
            })
            .catch(() => alert('Error analyzing password. Please try again.'))
            .finally(() => {
                analyzeBtn.innerHTML = '<i class="fas fa-search"></i> Analyze';
                analyzeBtn.disabled = false;
            });
        });
    }

    // Enter key support
    if (passwordInput) {
        passwordInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') analyzeBtn.click();
        });
    }

    function displayResults(data) {
        const badge = document.getElementById('strengthBadge');
        const score = document.getElementById('strengthScore');
        const progress = document.getElementById('strengthProgress');

        badge.textContent = data.rating;
        badge.className = 'strength-badge ' + data.color;
        score.textContent = data.score + '/' + data.max_score;

        const pct = (data.score / data.max_score) * 100;
        progress.style.width = pct + '%';
        progress.className = 'progress-bar bg-' + data.color;

        document.getElementById('analyzerPasswordLength').textContent = data.length + ' chars';
        document.getElementById('entropyValue').textContent = data.entropy + ' bits';
        document.getElementById('crackTime').textContent = data.crack_time;

        // Breach status
        const breachEl = document.getElementById('breachStatus');
        const breach = data.breach_status;

        if (breach.is_breached === true) {
            breachEl.innerHTML = '<i class="fas fa-exclamation-triangle"></i><div class="ms-2"><strong>COMPROMISED</strong><br><small>Found in ' + breach.count.toLocaleString() + ' breaches</small></div>';
            breachEl.className = 'breach-status compromised';
        } else if (breach.is_breached === false) {
            breachEl.innerHTML = '<i class="fas fa-shield-alt"></i><span class="ms-2">Not found in known breaches</span>';
            breachEl.className = 'breach-status safe';
        } else {
            breachEl.innerHTML = '<i class="fas fa-exclamation-circle"></i><span class="ms-2">Unable to check: ' + breach.error + '</span>';
            breachEl.className = 'breach-status error';
        }

        // Feedback
        const feedbackList = document.getElementById('feedbackList');
        feedbackList.innerHTML = '';

        const icons = { success: 'fa-check-circle', warning: 'fa-exclamation-triangle', error: 'fa-times-circle' };

        data.feedback.forEach(fb => {
            const item = document.createElement('div');
            item.className = 'feedback-item ' + fb.type;
            item.innerHTML = '<i class="fas ' + icons[fb.type] + '"></i><span>' + fb.message + '</span>';
            feedbackList.appendChild(item);
        });
    }

    // Generator sliders
    const lengthSlider = document.getElementById('generatorPasswordLength');
    const lengthValue = document.getElementById('lengthValue');
    const wordSlider = document.getElementById('wordCount');
    const wordValue = document.getElementById('wordCountValue');

    if (lengthSlider && lengthValue) {
        lengthSlider.addEventListener('input', function() { lengthValue.textContent = this.value; });
    }
    if (wordSlider && wordValue) {
        wordSlider.addEventListener('input', function() { wordValue.textContent = this.value; });
    }

    // Password generation
    const genPasswordBtn = document.getElementById('generatePassword');
    const genPassphraseBtn = document.getElementById('generatePassphrase');
    const genResult = document.getElementById('generatedResult');
    const genInput = document.getElementById('generatedPassword');

    if (genPasswordBtn) {
        genPasswordBtn.addEventListener('click', function() {
            generateRequest('password', {
                length: parseInt(lengthSlider.value),
                include_symbols: document.getElementById('includeSymbols').checked
            });
        });
    }

    if (genPassphraseBtn) {
        genPassphraseBtn.addEventListener('click', function() {
            generateRequest('passphrase', { word_count: parseInt(wordSlider.value) });
        });
    }

    function generateRequest(type, options) {
        const btn = type === 'password' ? genPasswordBtn : genPassphraseBtn;
        const original = btn.innerHTML;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Generating...';
        btn.disabled = true;

        fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ type, ...options })
        })
        .then(r => {
            if (!r.ok) throw new Error('Server error');
            return r.json();
        })
        .then(data => {
            genInput.value = data.password;
            genResult.style.display = 'block';
            genResult.scrollIntoView({ behavior: 'smooth' });
        })
        .catch(() => alert('Error generating password. Please try again.'))
        .finally(() => { btn.innerHTML = original; btn.disabled = false; });
    }

    // Copy
    const copyBtn = document.getElementById('copyPassword');
    if (copyBtn) {
        copyBtn.addEventListener('click', function() {
            navigator.clipboard.writeText(genInput.value).then(() => {
                const orig = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i>';
                this.classList.add('btn-success');
                this.classList.remove('btn-outline-primary');
                setTimeout(() => {
                    this.innerHTML = orig;
                    this.classList.remove('btn-success');
                    this.classList.add('btn-outline-primary');
                }, 1500);
            });
        });
    }

    // Analyze generated password
    const analyzeGenBtn = document.getElementById('analyzeGenerated');
    if (analyzeGenBtn) {
        analyzeGenBtn.addEventListener('click', function() {
            if (!genInput.value) return;
            document.querySelector('[data-section="analyzer"]').click();
            passwordInput.value = genInput.value;
            setTimeout(() => analyzeBtn.click(), 300);
        });
    }
});
