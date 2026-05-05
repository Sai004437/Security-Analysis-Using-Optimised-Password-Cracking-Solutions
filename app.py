from flask import Flask, render_template, request
import hashlib, time, json, os

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'sample_hashes.json')

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/prediction')
def prediction():
    return render_template('prediction.html')

@app.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html')

# Brute-force demo
@app.route('/brute', methods=['GET','POST'])
def brute():
    result = None
    if request.method == 'POST':
        password = request.form.get('password','').strip()
        charset = request.form.get('charset','abc123')
        try:
            maxlen = int(request.form.get('maxlen','3'))
        except:
            maxlen = 3
        attempts = 0
        found = False
        start = time.time()
        # tiny safe brute force: breadth-first generation up to maxlen
        pool = ['']
        for L in range(1, maxlen+1):
            new = []
            for p in pool:
                for c in charset:
                    attempts += 1
                    cand = p + c
                    if cand == password:
                        found = True
                        elapsed = time.time() - start
                        result = {'attempts': attempts, 'found': True, 'password': cand, 'elapsed': round(elapsed,2)}
                        return render_template('brute.html', result=result)
                    new.append(cand)
            pool = new
        elapsed = time.time() - start
        result = {'attempts': attempts, 'found': False, 'password': None, 'elapsed': round(elapsed,2)}
    return render_template('brute.html', result=result)

# Dictionary demo
@app.route('/dictionary', methods=['GET','POST'])
def dictionary():
    result = None
    if request.method == 'POST':
        password = request.form.get('password','').strip()
        raw = request.form.get('dictlist','').strip()
        words = [w.strip() for w in raw.splitlines() if w.strip()]
        attempts = 0
        start = time.time()
        for w in words:
            attempts += 1
            if w == password:
                elapsed = time.time() - start
                result = {'attempts': attempts, 'found': True, 'password': w, 'elapsed': round(elapsed,2)}
                return render_template('dictionary.html', result=result)
        elapsed = time.time() - start
        result = {'attempts': attempts, 'found': False, 'password': None, 'elapsed': round(elapsed,2)}
    return render_template('dictionary.html', result=result)

# Adaptive demo
@app.route('/adaptive', methods=['GET','POST'])
def adaptive():
    result = None
    if request.method == 'POST':
        password = request.form.get('password','').strip()
        raw = request.form.get('dictlist','').strip()
        dict_words = [w.strip() for w in raw.splitlines() if w.strip()]
        charset = request.form.get('charset','abc123')
        attempts = 0
        start = time.time()
        # try dictionary
        for w in dict_words:
            attempts += 1
            if w == password:
                elapsed = time.time() - start
                result = {'attempts': attempts, 'found': True, 'password': w, 'stage':'dictionary','elapsed': round(elapsed,2)}
                return render_template('adaptive.html', result=result)
        # then short brute
        for L in range(1,3):
            pool = ['']
            for _ in range(L):
                new = []
                for p in pool:
                    for c in charset:
                        attempts +=1
                        cand = p + c
                        if cand == password:
                            elapsed = time.time() - start
                            result = {'attempts': attempts, 'found': True, 'password': cand, 'stage':'bruteforce','elapsed': round(elapsed,2)}
                            return render_template('adaptive.html', result=result)
                        new.append(cand)
                pool = new
        elapsed = time.time() - start
        result = {'attempts': attempts, 'found': False, 'password': None, 'stage':'exhausted','elapsed': round(elapsed,2)}
    return render_template('adaptive.html', result=result)

# HashLab
@app.route('/hashlab', methods=['GET','POST'])
def hashlab():
    result = None
    if request.method == 'POST':
        pwd = request.form.get('password','')
        salt = request.form.get('salt','') or 'demo_salt'
        unsalted = hashlib.sha256(pwd.encode()).hexdigest()
        salted = hashlib.sha256((pwd+salt).encode()).hexdigest()
        result = {'password': pwd, 'salt': salt, 'unsalted': unsalted, 'salted': salted}
    return render_template('hashlab.html', result=result)

# Rainbow (uses small sample table)
@app.route('/rainbow', methods=['GET','POST'])
def rainbow():
    result = None
    # load demo table
    demo = {}
    try:
        with open(DATA_FILE, 'r') as f:
            demo = json.load(f)
    except:
        demo = {}
    if request.method == 'POST':
        hashv = request.form.get('hash','').strip()
        attempts = 0
        start = time.time()
        for h,p in demo.items():
            attempts += 1
            if h == hashv:
                elapsed = time.time() - start
                result = {'attempts': attempts, 'found': True, 'password': p, 'elapsed': round(elapsed,2)}
                return render_template('rainbow.html', result=result)
        elapsed = time.time() - start
        result = {'attempts': attempts, 'found': False, 'password': None, 'elapsed': round(elapsed,2)}
    return render_template('rainbow.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)
