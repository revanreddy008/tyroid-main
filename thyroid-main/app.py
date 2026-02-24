from flask import Flask, render_template, request, jsonify
from agents import run_pipeline, PatientData

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        # Parse boolean flags safely
        def get_bool(key):
            return data.get(key, False)

        patient = PatientData(
            age=int(data.get('age', 52)),
            sex=data.get('sex', 'Female'),
            tsh=float(data.get('tsh', 0)),
            t3=float(data.get('t3', 0)),
            tt4=float(data.get('tt4', 0)),
            t4u=float(data.get('t4u', 0)),
            fti=float(data.get('fti', 0)),
            
            # History
            on_thyroxine=get_bool('on_thyroxine'),
            on_antithyroid_meds=get_bool('on_antithyroid_meds'),
            sick=get_bool('sick'),
            pregnant=get_bool('pregnant'),
            thyroid_surgery=get_bool('thyroid_surgery'),
            i131_treatment=get_bool('i131_treatment'),
            query_hypothyroid=get_bool('query_hypothyroid'),
            query_hyperthyroid=get_bool('query_hyperthyroid'),
            lithium=get_bool('lithium'),
            goitre=get_bool('goitre'),
            tumor=get_bool('tumor'),
            hypopituitary=get_bool('hypopituitary'),
            psych=get_bool('psych')
        )
        
        result = run_pipeline(patient)
        return jsonify(result)
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    print("Starting Thyroid Triage Web App...")
    app.run(debug=True, port=5000)
