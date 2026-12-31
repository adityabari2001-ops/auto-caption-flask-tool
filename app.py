from flask import Flask, request, jsonify, Response

app = Flask(__name__)


def format_timestamp(seconds: float) -> str:
    """Convert seconds into SRT timestamp format (HH:MM:SS,mmm)."""
    millis = int(round((seconds - int(seconds)) * 1000))
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_srt(lines: list[str], seconds_per_line: float = 2.5) -> str:
    """Generate SRT subtitle text from a list of caption lines."""
    srt_blocks = []
    current_time = 0.0

    for idx, line in enumerate(lines, start=1):
        clean_line = line.strip()
        if not clean_line:
            continue
        start = format_timestamp(current_time)
        end = format_timestamp(current_time + seconds_per_line)
        srt_blocks.append(f"{idx}\n{start} --> {end}\n{clean_line}\n")
        current_time += seconds_per_line

    return "\n".join(srt_blocks)


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "service": "auto-caption-flask-tool",
        "endpoints": ["/generate-srt"]
    })


@app.route("/generate-srt", methods=["POST"])
def generate_srt():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    duration = float(data.get("seconds_per_line", 2.5))

    if not text.strip():
        return jsonify({"error": "Please provide 'text' in JSON body."}), 400

    lines = text.splitlines()
    srt_output = build_srt(lines, seconds_per_line=duration)
    return Response(srt_output, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=True)
