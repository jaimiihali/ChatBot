from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json, os, csv, datetime

# Create Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
CORS(app)  # Allow frontend JS to talk to backend

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

# Load FAQs from JSON file
with open(os.path.join(DATA_DIR, 'faqs.json'), encoding="utf-8") as f:
    FAQs = json.load(f)

# Function to calculate similarity between question & FAQ
def score_query(q1, q2):
    a = set(q1.lower().split())
    b = set(q2.lower().split())
    inter = len(a & b)
    union = len(a | b) or 1
    return inter / union

# API: Search FAQ
@app.route('/api/faq/search')
def search():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify(matches=[])
    scored = sorted(
        [{'q': f['q'], 'a': f['a'], 'score': score_query(q, f['q'])} for f in FAQs],
        key=lambda x: x['score'],
        reverse=True
    )[:3]
    return jsonify(matches=scored)

# API: Feedback logger
@app.route('/api/faq/feedback', methods=['POST'])
def feedback():
    data = request.json
    filepath = os.path.join(DATA_DIR, 'feedback.csv')
    with open(filepath, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.datetime.utcnow().isoformat(),
            data.get('question', ''),
            data.get('matched_q', ''),
            data.get('score', 0),
            data.get('helpful', False)
        ])
    return ('', 201)

# Serve frontend (index.html)
@app.route('/')
def root():
    return send_from_directory(app.static_folder, 'index.html')

# Run app
if __name__ == '__main__':
    app.run(port=3000, debug=True)
