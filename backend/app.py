import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
# Enable CORS for the frontend deployed on Vercel
CORS(app)

# Health check route
@app.route('/')
def home():
    return jsonify({"status": "Currency API is running"})

# Currency conversion API
@app.route('/convert')
def convert():
    from_currency = request.args.get('from')
    to_currency = request.args.get('to')
    amount = request.args.get('amount')

    if not from_currency or not to_currency or not amount:
        return jsonify({"error": "Missing parameters"}), 400

    try:
        amount = float(amount)
    except ValueError:
        return jsonify({"error": "Invalid amount"}), 400

    url = f"https://open.er-api.com/v6/latest/{from_currency}"
    response = requests.get(url)

    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch exchange rates"}), 500

    data = response.json()
    rate = data["rates"].get(to_currency)

    if rate is None:
        return jsonify({"error": "Invalid currency code"}), 400

    converted = rate * amount

    return jsonify({
        "from": from_currency,
        "to": to_currency,
        "amount": amount,
        "converted": round(converted, 2)
    })

if __name__ == "__main__":
    # Use the port assigned by Render, default to 5000 for local dev
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)