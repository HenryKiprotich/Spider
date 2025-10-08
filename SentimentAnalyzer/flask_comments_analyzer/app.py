import os 
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# ✅ Load environment variables from `.env` file
load_dotenv()

# ✅ Hugging Face API Key (Stored in .env file)
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# ✅ Hugging Face Model Name (Used for Sentiment Analysis)
MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment"

# ✅ Initialize Flask App
app = Flask(__name__)
CORS(app)  # ✅ Enable Cross-Origin Resource Sharing (CORS) to allow frontend access

# ✅ Global Storage for Counting Comments and Sentiments
comment_stats = {
    "total_comments": 0,  # Total number of comments analyzed
    "positive_comments": 0,  # Number of positive sentiment comments
    "negative_comments": 0,  # Number of negative sentiment comments
    "neutral_comments": 0,  # Number of neutral sentiment comments
    "comments_per_platform": {}  # Stores per-platform comment counts
}

# ✅ Function to analyze sentiment using Hugging Face API
def predict_sentiment(text):
    """Sends text to Hugging Face API and returns sentiment classification."""
    url = f"https://api-inference.huggingface.co/models/{MODEL_NAME}"
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    payload = {"inputs": text}

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()  # ✅ Raise an error if the request fails
    except requests.exceptions.Timeout:
        return "Error: Timeout"
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"

    result = response.json()
    
    # ✅ Mapping Hugging Face labels to human-readable sentiment categories
    sentiment_map = {0: "Negative", 1: "Neutral", 2: "Positive"}

    try:
        # ✅ Extracting the predicted sentiment label (e.g., "LABEL_2" → "Positive")
        prediction = int(result[0][0]["label"].split("_")[-1])
        return sentiment_map.get(prediction, "Unknown")
    except:
        return "Unknown"  # ✅ Return "Unknown" if parsing fails

# ✅ Function to detect Purchase Intent based on keywords
def detect_purchase_intent(text):
    """Checks if the comment suggests an intent to buy the product."""
    purchase_keywords = [
        "buy", "purchase", "order", "getting this", "interested", 
        "need this", "want this"
    ]
    
    # ✅ Convert text to lowercase and check if any purchase-related keywords are present
    return "Yes" if any(keyword in text.lower() for keyword in purchase_keywords) else "No"

# ✅ API Route: Analyze Comments (POST request)
@app.route("/analyze", methods=["POST"])
def analyze_comments():
    """
    Receives a batch of comments, analyzes sentiment & purchase intent, 
    and updates aggregated statistics.
    """
    data = request.json  # ✅ Get JSON data from request
    comments_list = data.get("comments", [])  # ✅ Extract comments list

    results = []  # ✅ Stores processed comments and their sentiment analysis

    for item in comments_list:
        platform = item.get("platform", "Unknown")  # ✅ Extract platform (default: Unknown)
        username = item.get("username", "Anonymous")  # ✅ Extract username (default: Anonymous)
        comment = item.get("text", "").strip()  # ✅ Extract and clean the comment text

        if not comment:
            continue  # ✅ Skip empty comments

        # ✅ Perform sentiment analysis
        sentiment = predict_sentiment(comment)
        # ✅ Detect purchase intent
        purchase_intent = detect_purchase_intent(comment)

        # ✅ Update global comment statistics
        comment_stats["total_comments"] += 1
        if sentiment == "Positive":
            comment_stats["positive_comments"] += 1
        elif sentiment == "Negative":
            comment_stats["negative_comments"] += 1
        else:
            comment_stats["neutral_comments"] += 1

        # ✅ Track per-platform statistics
        if platform not in comment_stats["comments_per_platform"]:
            comment_stats["comments_per_platform"][platform] = {
                "total": 0,
                "positive": 0,
                "negative": 0,
                "neutral": 0
            }

        # ✅ Increment counts for the detected sentiment under the platform
        comment_stats["comments_per_platform"][platform]["total"] += 1
        comment_stats["comments_per_platform"][platform][sentiment.lower()] += 1

        # ✅ Store results for frontend display
        results.append({
            "platform": platform,
            "username": username,
            "comment": comment,
            "sentiment": sentiment,
            "purchase_intent": purchase_intent
        })

    return jsonify(results), 200  # ✅ Return processed results with HTTP 200 status

# ✅ API Route: Get Aggregated Comment Data for Dashboard (GET request)
@app.route("/total", methods=["GET"])
def get_totals():
    """Returns aggregated sentiment statistics per platform for visualization."""
    platform_summary = []  # ✅ List to store summary for each platform
    
    # ✅ Iterate through each platform and its corresponding statistics
    for platform, data in comment_stats["comments_per_platform"].items():
        platform_summary.append({
            "platform": platform,
            "totalComments": data["total"],
            "positiveComments": data["positive"],
            "negativeComments": data["negative"],
            "neutralComments": data["neutral"]
        })

    return jsonify(platform_summary), 200  # ✅ Return aggregated statistics with HTTP 200 status

# ✅ API Route: Clear All Data (POST request)
@app.route("/clear", methods=["POST"])
def clear_data():
    """Clears all stored comments and resets the dashboard statistics."""
    global comment_stats  # ✅ Access global comment statistics dictionary
    comment_stats = {
        "total_comments": 0,
        "positive_comments": 0,
        "negative_comments": 0,
        "neutral_comments": 0,
        "comments_per_platform": {}  # ✅ Reset per-platform stats
    }
    return jsonify({"message": "All data has been cleared successfully"}), 200

# ✅ Start Flask Server when running the script directly

@app.route('/')
def home():
    return jsonify({"message": "Flask is running!"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)  # ✅ Run the server on port 5000
