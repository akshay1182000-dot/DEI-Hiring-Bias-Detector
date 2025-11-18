
DEI Hiring Bias Detector - Demo (Flask app)

Files:
- app.py               : Flask application (run this)
- templates/index.html : HTML template for input and results
- requirements.txt     : pip dependencies

How to run locally:
1. Ensure Python 3.8+ is installed.
2. In a terminal, navigate to the folder containing app.py.
3. (Optional) Create a virtual environment:
   python -m venv venv
   source venv/bin/activate   # mac/linux
   venv\Scripts\activate      # windows
4. Install dependencies:
   pip install -r requirements.txt
5. Run the app:
   python app.py
6. Open a browser and go to:
   http://127.0.0.1:7860

Usage:
- Paste any Job Description text and click Analyze.
- The app returns a fairness score, JD bias score, requirement strictness, highlighted text, and recommendations.

Note:
- This is a demo/prototype for assignment purposes. It is rule-based (lexicon + heuristics), not a trained ML model.
- Do not use for automated hiring decisions. Use as an advisory tool with human oversight.

