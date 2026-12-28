from flask import Flask, jsonify, send_from_directory
import urllib.request
import json
import os
import re

app = Flask(__name__, static_folder='static')

API_KEY = os.environ.get('ODDS_API_KEY')
BASE_URL = 'https://api.the-odds-api.com/v4'


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


def fetch_odds(url):
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            remaining = response.headers.get('x-requests-remaining', 'unknown')
            return jsonify({'data': data, 'remaining': remaining})
    except urllib.error.HTTPError as e:
        body = json.loads(e.read().decode())
        return jsonify({'error': body.get('message', str(e))}), e.code
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/odds/<sport>')
def get_odds(sport):
    return fetch_odds(
        f"{BASE_URL}/sports/{sport}/odds/"
        f"?apiKey={API_KEY}"
        f"&regions=us"
        f"&markets=h2h,spreads,totals"
        f"&oddsFormat=american"
        f"&dateFormat=iso"
    )


@app.route('/api/nhl/first-period/<event_id>')
def get_nhl_first_period(event_id):
    # Period markets are only served one game at a time.
    if not re.fullmatch(r'[0-9a-f]{32}', event_id):
        return jsonify({'error': 'Invalid event id'}), 400
    return fetch_odds(
        f"{BASE_URL}/sports/icehockey_nhl/events/{event_id}/odds"
        f"?apiKey={API_KEY}"
        f"&regions=us"
        f"&markets=alternate_totals_p1"
        f"&oddsFormat=american"
        f"&dateFormat=iso"
    )


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
