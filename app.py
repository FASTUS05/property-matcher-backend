# real_estate_ai/app.py (SLIGHTLY MODIFIED)
import os
import json
import requests
from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from flask_cors import CORS

app = Flask(__name__)
# Remove duplicate CORS configuration
# CORS(app)  # Allow sab origins ke liye (development ke liye theek hai)
# CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}})

# Add proper CORS configuration with all needed origins
CORS(app, resources={r"/*": {"origins": ["http://localhost:5173", "https://fastushomes.com","http://localhost:3000", "https://property-matcher-backend.up.railway.app"]}})


# URL of your FastAPI backend
FASTAPI_BASE_URL = os.getenv("FASTAPI_URL", "https://property-matcher-backend.up.railway.app" , )



@app.route("/")
def index():
    """Serves the main HTML page for the frontend."""
    return render_template("index.html")


@app.route("/match", methods=["POST"])
def match_properties():
    """
    Receives the sale URL from the frontend, forwards it to the FastAPI backend,
    and returns the results. If FastAPI is not available, returns mock data.
    """
    sale_url = request.json.get("sale_url")
    if not sale_url:
        return jsonify({"error": "No sale URL provided"}), 400

    fastapi_url = f"{FASTAPI_BASE_URL}/match"
    headers = {"Content-Type": "application/json"}

    try:
        # Send POST request to FastAPI backend with JSON body
        response = requests.post(
            fastapi_url, json={"sale_url": sale_url}, timeout=10
        )
        response.raise_for_status()
        results = response.json()
        return jsonify(results)
    except requests.exceptions.ConnectionError:
        print("⚠️ FastAPI backend not available, returning mock data")
        # Return mock data when FastAPI is not available
        mock_data = {
            "sale_listing": {
                "id": 1,
                "url": sale_url,
                "title": "Sample Property for Sale",
                "desc": "This is a sample property description for testing purposes.",
                "price": 5000000,
                "rooms": 3,
                "location": "Sample Location",
                "images": ["https://via.placeholder.com/400x250?text=Sample+Property"],
                "platform": "Mock Sale Portal"
            },
            "matches": [
                {
                    "id": 1,
                    "url": "https://example.com/rental/1",
                    "title": "Beautiful Apartment for Rent",
                    "desc": "Spacious apartment with modern amenities",
                    "price": 50000,
                    "rooms": 3,
                    "location": "Sample Location",
                    "images": ["https://via.placeholder.com/400x250?text=Rental+1"],
                    "platform": "Mock Rental Platform",
                    "final_score": 85.5,
                    "text_similarity": 78.2,
                    "image_similarity": 82.1,
                    "structured_similarity": 90.3
                },
                {
                    "id": 2,
                    "url": "https://example.com/rental/2",
                    "title": "Luxury Villa Rental",
                    "desc": "Premium villa with garden and parking",
                    "price": 75000,
                    "rooms": 4,
                    "location": "Sample Location",
                    "images": ["https://via.placeholder.com/400x250?text=Rental+2"],
                    "platform": "Mock Rental Platform",
                    "final_score": 78.9,
                    "text_similarity": 72.5,
                    "image_similarity": 75.8,
                    "structured_similarity": 88.4
                }
            ]
        }
        return jsonify(mock_data)
    except requests.exceptions.HTTPError as http_err:
        try:
            error_detail = response.json().get(
                "detail", f"HTTP error {response.status_code} from backend"
            )
        except json.JSONDecodeError:
            error_detail = response.text
        return jsonify(
            {"error": f"Backend communication error: {error_detail}"}
        ), response.status_code
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Request error: {e}, returning mock data")
        # Return mock data on any request error
        mock_data = {
            "sale_listing": {
                "id": 1,
                "url": sale_url,
                "title": "Sample Property for Sale",
                "desc": "This is a sample property description for testing purposes.",
                "price": 5000000,
                "rooms": 3,
                "location": "Sample Location",
                "images": ["https://via.placeholder.com/400x250?text=Sample+Property"],
                "platform": "Mock Sale Portal"
            },
            "matches": [
                {
                    "id": 1,
                    "url": "https://example.com/rental/1",
                    "title": "Beautiful Apartment for Rent",
                    "desc": "Spacious apartment with modern amenities",
                    "price": 50000,
                    "rooms": 3,
                    "location": "Sample Location",
                    "images": ["https://via.placeholder.com/400x250?text=Rental+1"],
                    "platform": "Mock Rental Platform",
                    "final_score": 85.5,
                    "text_similarity": 78.2,
                    "image_similarity": 82.1,
                    "structured_similarity": 90.3
                }
            ]
        }
        return jsonify(mock_data)


@app.route("/export_csv", methods=["POST"])
def export_csv():
    results = request.get_json()
    if not results or not results.get("matches"):
        return jsonify({"error": "No data for export."}), 400

    df = pd.DataFrame(results["matches"])
    # Select relevant columns for CSV export
    df_export = df[
        [
            "platform",
            "title",
            "url",
            "final_score",
            "text_similarity",
            "image_similarity",
            "structured_similarity",
            "image",
            "price",
            "rooms",
            "location",
        ]
    ]

    # Rename columns for better readability in CSV
    df_export.columns = [
        "Platform",
        "Title",
        "URL",
        "Final Similarity Score (%)",
        "Text Similarity (%)",
        "Image Similarity (%)",
        "Structured Similarity (%)",
        "Image URL",
        "Price",
        "Rooms",
        "Location",
    ]

    output = BytesIO()
    df_export.to_csv(output, index=False, encoding="utf-8")
    output.seek(0)
    return send_file(
        output,
        mimetype="text/csv",
        as_attachment=True,
        download_name="rental_matches.csv",
    )


@app.route("/export_pdf", methods=["POST"])
def export_pdf():
    results = request.get_json()
    if not results or not results.get("matches"):
        return jsonify({"error": "No data for export."}), 400

    output = BytesIO()
    p = canvas.Canvas(output, pagesize=letter)
    width, height = letter
    margin = 50

    p.setFont("Helvetica-Bold", 16)
    p.drawString(margin, height - margin, "Real Estate Rental Matches")

    y_position = height - margin - 40
    p.setFont("Helvetica", 10)

    # Add Sale Listing Info
    sale_listing = results.get("sale_listing", {})
    if sale_listing:
        p.setFont("Helvetica-Bold", 12)
        p.drawString(
            margin, y_position, f"Property for Sale: {sale_listing.get('title', 'N/A')}"
        )
        y_position -= 15
        p.setFont("Helvetica", 10)
        p.drawString(margin, y_position, f"URL: {sale_listing.get('url', 'N/A')}")
        y_position -= 12
        p.drawString(
            margin,
            y_position,
            f"Description: {sale_listing.get('desc', 'N/A')[:100]}...",
        )
        y_position -= 12
        p.drawString(
            margin, y_position, f"Price: PKR {sale_listing.get('price', 0.0):,.0f}"
        )
        y_position -= 12
        p.drawString(margin, y_position, f"Rooms: {sale_listing.get('rooms', 'N/A')}")
        y_position -= 12
        p.drawString(
            margin, y_position, f"Location: {sale_listing.get('location', 'N/A')}"
        )
        y_position -= 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(margin, y_position, "Top Rental Matches:")
    y_position -= 15

    for i, match in enumerate(results["matches"][:10]):  # Limit to top 10 for PDF
        # Check if new page is needed
        if y_position < (
            margin + 60
        ):  # Arbitrary threshold to ensure enough space for card
            p.showPage()
            y_position = height - margin - 40
            p.setFont("Helvetica-Bold", 14)
            p.drawString(margin, y_position, "Real Estate Rental Matches (continued)")
            y_position -= 30
            p.setFont("Helvetica", 10)

        p.setFont("Helvetica-Bold", 10)
        p.drawString(
            margin,
            y_position,
            f"{i + 1}. {match.get('title', 'N/A')} ({match.get('platform', 'N/A')})",
        )
        y_position -= 12
        p.setFont("Helvetica", 9)
        p.drawString(
            margin + 10, y_position, f"Similarity: {match.get('final_score', 'N/A')}%"
        )
        y_position -= 10
        p.drawString(
            margin + 10,
            y_position,
            f"Price: PKR {match.get('price', 0.0):,.0f}, Rooms: {match.get('rooms', 'N/A')}",
        )
        y_position -= 10
        p.drawString(
            margin + 10, y_position, f"Location: {match.get('location', 'N/A')}"
        )
        y_position -= 10
        p.drawString(margin + 10, y_position, f"URL: {match.get('url', 'N/A')}")
        y_position -= 20

    p.save()
    output.seek(0)
    return send_file(
        output,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="rental_matches.pdf",
    )


@app.route("/health")
def health():
    """Health check for the Flask app."""
    return "Flask app is running!", 200


if __name__ == "__main__":
    # Ensure the 'data' directory exists for caches and indexes
    os.makedirs("data", exist_ok=True)
    
    # Get port from Railway environment variable
    port = int(os.environ.get('PORT', 5000))
    debug = not os.environ.get('RAILWAY_ENVIRONMENT', False)
    
    print(f"Flask frontend running on port {port}")
    print(f"Ensure FastAPI backend is running on {FASTAPI_BASE_URL}")
    app.run(debug=debug, host='0.0.0.0', port=port)
