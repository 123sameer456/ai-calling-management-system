from flask import Flask, render_template, jsonify
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Load configuration from environment variables
API_TOKEN = os.getenv("VAPI_API_KEY")
ASSISTANT_ID = os.getenv("VAPI_ASSISTANT_ID")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
BASE_URL = "https://api.vapi.ai/v2/call"
CREATE_CALL_URL = "https://api.vapi.ai/call"

# Validate required environment variables
if not API_TOKEN:
    raise ValueError("VAPI_API_KEY not found in environment variables")
if not ASSISTANT_ID:
    raise ValueError("VAPI_ASSISTANT_ID not found in environment variables")
if not PHONE_NUMBER_ID:
    raise ValueError("PHONE_NUMBER_ID not found in environment variables")

def get_calls_details():
    """
    Fetches all calls from Vapi and extracts selected fields.
    Returns:
        List of dicts with call details.
    """
    headers = {
        "Authorization": f"Bearer {API_TOKEN}"
    }

    try:
        response = requests.get(BASE_URL, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        calls = []
        
        for item in data.get("results", []):
            call_data = {
                "id": item.get("id"),
                "assistantId": item.get("assistantId"),
                "startedAt": item.get("startedAt"),
                "endedAt": item.get("endedAt"),
                "transcript": item.get("transcript"),
                "recordingUrl": item.get("recordingUrl"),
                "summary": item.get("summary"),
                "cost": item.get("cost"),
                "assistant": item.get("assistant"),
                "phoneNumber": item.get("phoneNumber"),
                "status": item.get("status"),
                "endedReason": item.get("endedReason"),
                "messages": [
                    {"message": m.get("message"), "role": m.get("role")}
                    for m in item.get("messages", [])
                ],
                "combinedRecordingUrl": item.get("recording", {}).get("combinedUrl") if isinstance(item.get("recording"), dict) else None
            }
            calls.append(call_data)
        
        return calls
    except Exception as e:
        print(f"Error fetching calls: {e}")
        return []

@app.route('/')
def index():
    calls_data = get_calls_details()
    
    # Calculate dashboard metrics
    total_calls = len(calls_data)
    completed_calls = len([c for c in calls_data if c.get('status') == 'ended'])
    total_cost = sum(c.get('cost') or 0 for c in calls_data)
    avg_cost = total_cost / total_calls if total_calls > 0 else 0
    
    # Call duration analysis
    durations = []
    for call in calls_data:
        if call.get('startedAt') and call.get('endedAt'):
            try:
                start = datetime.fromisoformat(call['startedAt'].replace('Z', '+00:00'))
                end = datetime.fromisoformat(call['endedAt'].replace('Z', '+00:00'))
                duration = (end - start).total_seconds()
                durations.append(duration)
            except:
                pass
    
    avg_duration = sum(durations) / len(durations) if durations else 0
    
    # End reasons analysis
    end_reasons = {}
    for call in calls_data:
        reason = call.get('endedReason') or 'Unknown'
        end_reasons[reason] = end_reasons.get(reason, 0) + 1
    
    # Status breakdown
    status_counts = {}
    for call in calls_data:
        status = call.get('status') or 'Unknown'
        status_counts[status] = status_counts.get(status, 0) + 1
    
    # Recent calls (last 5) with duration calculation
    recent_calls_raw = sorted(calls_data, key=lambda x: x.get('startedAt') or '', reverse=True)[:5]
    recent_calls = []
    for call in recent_calls_raw:
        call_copy = call.copy()
        # Calculate duration
        if call.get('startedAt') and call.get('endedAt'):
            try:
                start = datetime.fromisoformat(call['startedAt'].replace('Z', '+00:00'))
                end = datetime.fromisoformat(call['endedAt'].replace('Z', '+00:00'))
                call_copy['duration_seconds'] = int((end - start).total_seconds())
            except:
                call_copy['duration_seconds'] = None
        else:
            call_copy['duration_seconds'] = None
        recent_calls.append(call_copy)
    
    # Success rate calculation
    successful_calls = len([c for c in calls_data if c.get('transcript') and len(c.get('transcript') or '') > 100])
    success_rate = (successful_calls / total_calls * 100) if total_calls > 0 else 0
    
    dashboard_data = {
        'total_calls': total_calls,
        'completed_calls': completed_calls,
        'successful_calls': successful_calls,
        'success_rate': round(success_rate, 1),
        'total_cost': round(total_cost, 2),
        'avg_cost': round(avg_cost, 4),
        'avg_duration': round(avg_duration, 2),
        'end_reasons': end_reasons,
        'status_counts': status_counts,
        'recent_calls': recent_calls,
        'durations': durations
    }
    
    return render_template('dashboard.html', data=dashboard_data)

@app.route('/calls')
def calls():
    calls_data = get_calls_details()
    return render_template('calls.html', calls=calls_data)

@app.route('/calling')
def calling():
    return render_template('calling.html')

@app.route('/api/calls')
def api_calls():
    calls_data = get_calls_details()
    return jsonify(calls_data)




@app.route('/api/create-call', methods=['POST'])
def create_call():
    """Create a single outbound call"""
    from flask import request
    
    data = request.json
    phone_number = data.get('phone_number', '').strip()
    customer_name = data.get('customer_name', '').strip()
    
    # Clean phone number
    phone_number = clean_phone_number(phone_number)
    
    if not phone_number:
        return jsonify({'error': 'Valid phone number is required'}), 400
    
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "assistantId": ASSISTANT_ID,
        "customer": {
            "number": phone_number
        },
        "phoneNumberId": PHONE_NUMBER_ID
    }
    
    if customer_name:
        payload["customer"]["name"] = customer_name
    
    try:
        response = requests.post(CREATE_CALL_URL, headers=headers, json=payload)
        response.raise_for_status()
        return jsonify(response.json()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bulk-calls', methods=['POST'])
def bulk_call():
    """Create multiple calls from CSV upload"""
    from flask import request
    import csv
    import io
    import time
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Only CSV files are allowed'}), 400
    
    try:
        # Read CSV file
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        headers = {
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json"
        }
        
        results = []
        
        for row in csv_reader:
            phone_number = row.get('phone_number', '').strip()
            
            if not phone_number:
                continue
            
            # Clean phone number
            phone_number = clean_phone_number(phone_number)
            
            if not phone_number:
                results.append({
                    'phone': row.get('phone_number', ''),
                    'status': 'failed',
                    'error': 'Invalid phone number'
                })
                continue
            
            payload = {
                "assistantId": ASSISTANT_ID,
                "customer": {
                    "number": phone_number
                },
                "phoneNumberId": PHONE_NUMBER_ID
            }
            
            # Add name if available
            if 'name' in row and row['name'].strip():
                payload["customer"]["name"] = row['name'].strip()
            
            try:
                response = requests.post(CREATE_CALL_URL, headers=headers, json=payload)
                response.raise_for_status()
                call_data = response.json()
                
                results.append({
                    'phone': phone_number,
                    'status': 'success',
                    'call_id': call_data.get('id'),
                    'call_status': call_data.get('status')
                })
                
                # Add delay to avoid rate limiting
                time.sleep(0.5)
                
            except Exception as e:
                results.append({
                    'phone': phone_number,
                    'status': 'failed',
                    'error': str(e)
                })
        
        return jsonify({
            'total': len(results),
            'successful': len([r for r in results if r['status'] == 'success']),
            'failed': len([r for r in results if r['status'] == 'failed']),
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/call-status/<call_id>')
def call_status(call_id):
    """Get status of a specific call"""
    headers = {
        "Authorization": f"Bearer {API_TOKEN}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/{call_id}", headers=headers)
        response.raise_for_status()
        return jsonify(response.json()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def clean_phone_number(phone):
    """Clean and format phone number to E.164 format"""
    import re
    
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # If no + at start, add +1 for US numbers (adjust based on your needs)
    if not cleaned.startswith('+'):
        if len(cleaned) == 10:
            cleaned = '+1' + cleaned
        elif len(cleaned) == 11 and cleaned.startswith('1'):
            cleaned = '+' + cleaned
        else:
            cleaned = '+' + cleaned
    
    return cleaned

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)