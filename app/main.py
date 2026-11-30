import os

from flask import Flask, jsonify, request

from app.motion import motion_speed


app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(
        service="robot-control",
        version=os.getenv("APP_VERSION", "development"),
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/move")
def move():
    try:
        remaining = float(request.args.get("remaining", "2"))
        obstacle = float(request.args.get("obstacle", "10"))
        speed = motion_speed(remaining, obstacle)
    except (ValueError, TypeError) as error:
        return jsonify(error=str(error)), 400

    return jsonify(
        speed=speed,
        status="moving" if speed > 0 else "stopped",
    )
