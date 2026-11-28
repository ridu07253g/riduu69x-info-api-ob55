
from flask import Flask, request, jsonify
import os
import requests

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "name": "Free Fire Info API",
        "version": "1.0",
        "endpoints": [
            "/info?uid=123456789"
        ]
    })


@app.route("/info", methods=["GET"])
def info():
    uid = request.args.get("uid", "").strip()

    if not uid:
        return jsonify({
            "status": "error",
            "message": "UID is required"
        }), 400

    if not uid.isdigit():
        return jsonify({
            "status": "error",
            "message": "Invalid UID"
        }), 400

    api_url = os.environ.get("PLAYER_INFO_API")

    if not api_url:
        return jsonify({
            "status": "error",
            "message": "Player Info API is not configured"
        }), 503

    try:
        response = requests.get(
            api_url,
            params={"uid": uid},
            timeout=15
        )

        response.raise_for_status()

        try:
            data = response.json()
        except ValueError:
            return jsonify({
                "status": "error",
                "message": "Invalid API response"
            }), 502

        return jsonify({
            "status": "success",
            "data": data
        })

    except requests.Timeout:
        return jsonify({
            "status": "error",
            "message": "API request timed out"
        }), 504

    except requests.RequestException:
        return jsonify({
            "status": "error",
            "message": "Player Info API request failed"
        }), 502


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "message": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500
