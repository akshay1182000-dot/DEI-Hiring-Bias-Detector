
from flask import Flask, render_template, request, redirect, url_for
import re

app = Flask(__name__)

MASCULINE = {"rockstar", "aggressive", "dominant", "competitive", "assertive", "strong", "go-getter", "ninja", "hacker"}
FEMININE = {"supportive", "nurturing", "collaborative", "empathetic", "communal", "interpersonal"}
EXCLUSIONARY_PHRASES = ["recent grad", "need not apply", "top-tier", "elite university", "iits", "iits only", "young talent", "age less than", "age below"]

REPLACEMENTS = {
    "rockstar": "experienced",
    "aggressive": "proactive",
    "dominant": "collaborative",
    "competitive": "results-oriented",
    "assertive": "confident",
    "ninja": "skilled professional",
    "hacker": "developer",
    "young": "early-career",
    "recent grad": "early-career candidates welcome",
    "top-tier": "relevant qualifications or equivalent experience",
    "IIT": "relevant degree or equivalent industry experience"
}

def tokenize(text):
    text_clean = re.sub(r'[^\w\s\+]', ' ', text.lower())
    tokens = text_clean.split()
    return tokens

def count_exclusionary(text):
    tl = text.lower()
    count = 0
    for p in EXCLUSIONARY_PHRASES:
        if p in tl:
            count += 1
    return count

def detect_years_requirement(text):
    matches = re.findall(r'(\d+\+?\s*(?:years|yrs|year))', text.lower())
    return matches

def requirement_strictness_score(text):
    score = 0
    years = detect_years_requirement(text)
    for y in years:
        num = int(re.findall(r'\d+', y)[0])
        if num >= 8:
            score += 50
        elif num >= 5:
            score += 35
        elif num >= 3:
            score += 20
        else:
            score += 5
    if re.search(r'\b(top[- ]?tier|elite|only from|iits|iit)\b', text.lower()):
        score += 30
    return min(100, score)

def highlight_text(text):
    def repl(match):
        w = match.group(0).lower()
        sug = REPLACEMENTS.get(w, "")
        if sug:
            return f"<mark title='suggest: {sug}' style='background:#ffdddd'>{w} → {sug}</mark>"
        else:
            return f"<mark style='background:#ffdddd'>{w}</mark>"
    keys = set(list(MASCULINE) + list(FEMININE))
    if keys:
        pattern = r'\\b(' + '|'.join(sorted(keys, key=lambda x: -len(x))) + r')\\b'
        highlighted = re.sub(pattern, lambda m: repl(m), text, flags=re.IGNORECASE)
    else:
        highlighted = text
    for p in EXCLUSIONARY_PHRASES:
        highlighted = re.sub(re.escape(p), f"<mark style='background:#ffcccc'>{p}</mark>", highlighted, flags=re.IGNORECASE)
    return highlighted

def compute_jd_bias_score(text):
    tokens = tokenize(text)
    T = max(1, len(tokens))
    M = sum(1 for t in tokens if t in MASCULINE)
    F = sum(1 for t in tokens if t in FEMININE)
    E = count_exclusionary(text)
    B = 2*M + 1*F
    R = (B + 3*E) / T
    jd_bias = min(100, R * 1000)
    return {"T": T, "M": M, "F": F, "E": E, "B": B, "R": R, "jd_bias": jd_bias}

def score_jd(text):
    comp = compute_jd_bias_score(text)
    req_strict = requirement_strictness_score(text)
    resume_penalty = 0
    fairness = max(0, 100 - (0.6 * comp["jd_bias"] + 0.3 * req_strict + 0.1 * resume_penalty))
    highlighted = highlight_text(text)
    return {
        "jd_bias_score": round(comp["jd_bias"], 2),
        "requirement_strictness": round(req_strict, 2),
        "fairness_score": round(fairness, 2),
        "tokens": comp["T"],
        "masculine_hits": comp["M"],
        "feminine_hits": comp["F"],
        "exclusionary_hits": comp["E"],
        "highlighted_text": highlighted
    }

@app.route('/', methods=['GET','POST'])
def index():
    result = None
    jd_text = ""
    if request.method == 'POST':
        jd_text = request.form.get('jd_text','')
        result = score_jd(jd_text)
    return render_template('index.html', result=result, jd_text=jd_text)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860, debug=True)
