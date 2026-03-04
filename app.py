import os
import json
import traceback
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from fetchers import fetch_youtube_transcript, fetch_instagram_caption
from analyzer import analyze_videos

load_dotenv()

app = Flask(__name__)
CORS(app)

OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(OUTPUTS_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/fetch-transcript", methods=["POST"])
def fetch_transcript():
    """Fetch transcript/caption for a single video entry."""
    data = request.json
    url = data.get("url", "").strip()
    manual_caption = data.get("manual_caption", "").strip()
    platform = data.get("platform", "").lower()

    result = {"url": url, "platform": platform, "transcript": "", "caption": "", "error": None, "title": ""}

    try:
        if platform == "youtube":
            transcript, title = fetch_youtube_transcript(url)
            result["transcript"] = transcript
            result["title"] = title
        elif platform == "instagram":
            caption, title = fetch_instagram_caption(url)
            result["caption"] = caption
            result["title"] = title
        else:
            result["error"] = "Unknown platform"

        # If user also pasted manual caption/subtitle text, append it
        if manual_caption:
            result["caption"] = (result.get("caption", "") + "\n\n[User-provided subtitles/captions]:\n" + manual_caption).strip()

    except Exception as e:
        result["error"] = str(e)
        result["transcript"] = ""
        # Still use manual caption as fallback
        if manual_caption:
            result["caption"] = manual_caption

    return jsonify(result)


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Run full AI analysis on all fetched video data."""
    data = request.json
    videos = data.get("videos", [])
    topic = data.get("topic", "self improvement").strip()
    options = data.get("options", {})
    anthropic_key = data.get("anthropic_key", "").strip()

    if not videos:
        return jsonify({"error": "No videos provided"}), 400

    if not anthropic_key:
        anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not anthropic_key:
        return jsonify({"error": "No Anthropic API key found. Add it in the UI or in your .env file."}), 400

    try:
        result = analyze_videos(videos, topic, options, anthropic_key)
        # Save output
        save_report(result, topic)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/saved-reports")
def saved_reports():
    """List previously saved reports."""
    reports = []
    for f in sorted(os.listdir(OUTPUTS_DIR), reverse=True):
        if f.endswith(".md"):
            reports.append({"filename": f, "path": f"/outputs/{f}"})
    return jsonify(reports[:20])


@app.route("/outputs/<path:filename>")
def serve_output(filename):
    return send_from_directory(OUTPUTS_DIR, filename)


def save_report(result, topic):
    """Save analysis as a markdown file."""
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c if c.isalnum() or c in "-_ " else "" for c in topic).strip().replace(" ", "_")[:40]
    filename = f"{ts}_{safe_topic}.md"
    filepath = os.path.join(OUTPUTS_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# Insight Report: {topic}\n")
        f.write(f"*Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}*\n\n")
        f.write("---\n\n")
        f.write(result.get("markdown", ""))

    return filename


if __name__ == "__main__":
    print("\n🧠 Insight Engine is running!")
    print("👉 Open your browser and go to: http://localhost:5000\n")
    app.run(debug=False, port=5000)
