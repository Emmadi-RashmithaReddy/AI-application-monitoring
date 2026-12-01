from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return jsonify({
        "message": "AI Application Monitoring Backend is running!"
    })

@app.route("/api/status")
def status():
    return jsonify({
        "applications": 12,
        "healthy": 9,
        "issues": 3,
        "ai_confidence": 87
    })

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.json

    cpu = data.get("cpu", 0)
    memory = data.get("memory", 0)
    response_time = data.get("response_time", 0)

    if cpu > 80 or memory > 80 or response_time > 1000:
        result = {
            "status": "Anomaly Detected",
            "root_cause": "High resource usage or slow response time",
            "suggestion": "Check server load, database queries and application logs"
        }
    else:
        result = {
            "status": "Normal",
            "root_cause": "No major problem detected",
            "suggestion": "Continue monitoring the application"
        }

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, port=5000)