from flask import Flask, render_template, jsonify
import requests
from datetime import datetime
import os
import logging
import sys
from dotenv import load_dotenv
import time

from lead_func import extract_unique_contacts_to_excel , has_phone_or_email
from seed_data import get_seed_calls, find_seed_call
# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configure logging to stdout (so systemd can capture it)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Load configuration from environment variables
API_TOKEN = os.getenv("VAPI_API_KEY")
ASSISTANT_ID = os.getenv("VAPI_ASSISTANT_ID")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
LIST_CALLS_URL = "https://api.vapi.ai/v2/call"  # For listing all calls
CALL_DETAILS_URL = "https://api.vapi.ai/call"   # For individual call details/status
CREATE_CALL_URL = "https://api.vapi.ai/call"

# Demo mode: when enabled (default), every page/feature is served realistic
# seed data and no real VAPI calls are made. Set DEMO_MODE=false in .env to
# use the live VAPI API.
DEMO_MODE = os.getenv("DEMO_MODE", "true").strip().lower() in ("1", "true", "yes", "on")

# Validate required environment variables (only required for live mode)
if not DEMO_MODE:
    if not API_TOKEN:
        raise ValueError("VAPI_API_KEY not found in environment variables")
    if not ASSISTANT_ID:
        raise ValueError("VAPI_ASSISTANT_ID not found in environment variables")
    if not PHONE_NUMBER_ID:
        raise ValueError("PHONE_NUMBER_ID not found in environment variables")

def get_calls_details():
    """
    Fetches all calls from Vapi and extracts selected fields.
    Falls back to seed data in demo mode or when the API is unavailable.
    Returns:
        List of dicts with call details.
    """
    if DEMO_MODE:
        logger.info("DEMO_MODE enabled - serving seed call data")
        return get_seed_calls()

    headers = {
        "Authorization": f"Bearer {API_TOKEN}"
    }

    try:
        response = requests.get(LIST_CALLS_URL, headers=headers)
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
            if has_phone_or_email(item.get("transcript")):
                extract_unique_contacts_to_excel(
                    text=item.get("transcript"),
                    name="Not Defined",
                    summary=item.get("summary"),
                    output_file="leads.xlsx"
                )

        
        logger.info(f"Successfully fetched {len(calls)} calls from VAPI")
        return calls
    except Exception as e:
        logger.error(f"Error fetching calls: {e}")
        logger.info("Falling back to seed call data so the UI stays populated")
        return get_seed_calls()

from flask import send_file, abort
import os

@app.route("/download-leads", endpoint="download_leads")
def download_leads():
    file_path = "leads.xlsx"   # same directory as app.py

    if not os.path.exists(file_path):
        abort(404, description="Leads file not found")

    return send_file(
        file_path,
        as_attachment=True,
        download_name="leads.xlsx"
    )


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
    
    logger.info(f"Creating single call for {phone_number} ({customer_name or 'No name'})")
    
    # Clean phone number
    phone_number = clean_phone_number(phone_number)
    
    if not phone_number:
        logger.warning(f"Invalid phone number provided: {data.get('phone_number')}")
        return jsonify({'error': 'Valid phone number is required'}), 400
    
    # Demo mode: simulate a successful call creation
    if DEMO_MODE:
        fake_id = f"demo-{int(time.time())}-{phone_number.lstrip('+')[-4:]}"
        logger.info(f"DEMO_MODE: simulated call {fake_id} to {phone_number}")
        return jsonify({
            'id': fake_id,
            'status': 'queued',
            'customer': {'number': phone_number, 'name': customer_name or None},
            'assistantId': ASSISTANT_ID or 'seed-assistant',
            'phoneNumberId': PHONE_NUMBER_ID or 'seed-phone-number',
            'message': 'Demo mode: call simulated, no real call was placed.'
        }), 200
    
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
        result = response.json()
        logger.info(f"✓ Call created successfully: {result.get('id')} to {phone_number}")
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"✗ Failed to create call to {phone_number}: {e}")
        return jsonify({'error': str(e)}), 500

class _DemoResponse:
    """Minimal stand-in for requests.Response used in demo mode."""
    status_code = 201
    def __init__(self, payload):
        self._payload = payload
    def json(self):
        return self._payload
    def raise_for_status(self):
        pass


@app.route('/api/bulk-calls', methods=['POST'])
def bulk_call():
    """Create multiple calls from CSV/Excel upload"""
    from flask import request
    import csv
    import io
    import time
    import re
    
    logger.info("=" * 60)
    logger.info("📁 BULK CALL REQUEST RECEIVED")
    
    if 'file' not in request.files:
        logger.warning("No file uploaded in request")
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        logger.warning("Empty filename")
        return jsonify({'error': 'No file selected'}), 400
    
    # Check file extension
    file_ext = file.filename.lower().split('.')[-1]
    if file_ext not in ['csv', 'xlsx', 'xls']:
        logger.warning(f"Invalid file type: {file.filename}")
        return jsonify({'error': 'Only CSV and Excel files (.csv, .xlsx, .xls) are allowed'}), 400
    
    logger.info(f"Processing file: {file.filename} (type: {file_ext})")
    
    try:
        # Read file based on type
        rows = []
        
        if file_ext == 'csv':
            # Read CSV file - handle BOM and encoding issues
            try:
                # Try UTF-8 with BOM first
                content = file.stream.read().decode("utf-8-sig")
            except:
                # Fallback to regular UTF-8
                file.stream.seek(0)
                content = file.stream.read().decode("UTF8")
            
            stream = io.StringIO(content, newline=None)
            csv_reader = csv.DictReader(stream)
            rows = list(csv_reader)
            
            # Clean column names (remove BOM, whitespace, invisible characters)
            if rows:
                cleaned_rows = []
                for row in rows:
                    cleaned_row = {}
                    for key, value in row.items():
                        # Clean key: remove BOM, strip whitespace, remove invisible chars
                        clean_key = key.strip().strip('\ufeff').strip()
                        cleaned_row[clean_key] = value
                    cleaned_rows.append(cleaned_row)
                rows = cleaned_rows
            
            logger.info(f"CSV file parsed: {len(rows)} rows found")
        else:
            # Read Excel file
            try:
                import openpyxl
                from io import BytesIO
                
                workbook = openpyxl.load_workbook(BytesIO(file.read()))
                sheet = workbook.active
                
                # Get headers from first row
                headers_row = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))
                headers_list = [str(h).strip() if h else '' for h in headers_row]
                
                # Read data rows
                for row in sheet.iter_rows(min_row=2, values_only=True):
                    row_dict = {}
                    for idx, value in enumerate(row):
                        if idx < len(headers_list):
                            row_dict[headers_list[idx]] = str(value).strip() if value else ''
                    rows.append(row_dict)
                
                logger.info(f"Excel file parsed: {len(rows)} rows found")
            except ImportError:
                logger.error("openpyxl not installed - cannot read Excel files")
                return jsonify({'error': 'Excel file support not available. Please use CSV format.'}), 400
        
        # Check if we have any rows
        if not rows:
            logger.warning("No data rows found in file")
            return jsonify({'error': 'No data found in file'}), 400
        
        # Find phone number column (case-insensitive, multiple variations)
        phone_column = None
        name_column = None
        
        # Get all column names from first row
        if rows:
            all_columns = list(rows[0].keys())
            logger.info(f"Available columns: {all_columns}")
            
            # Phone number column variations
            phone_variations = [
                'phone_number', 'phone number', 'phonenumber', 
                'phone', 'number', 'numbers', 'phonenumbers',
                'mobile', 'cell', 'telephone', 'contact'
            ]
            
            # Name column variations
            name_variations = ['name', 'customer_name', 'customername', 'customer', 'contact_name']
            
            # Find phone column
            for col in all_columns:
                col_lower = col.lower().strip()
                if col_lower in phone_variations:
                    phone_column = col
                    logger.info(f"✓ Found phone column: '{phone_column}'")
                    break
            
            # Find name column
            for col in all_columns:
                col_lower = col.lower().strip()
                if col_lower in name_variations:
                    name_column = col
                    logger.info(f"✓ Found name column: '{name_column}'")
                    break
        
        if not phone_column:
            logger.error(f"No phone number column found. Available columns: {all_columns}")
            return jsonify({
                'error': f'Phone number column not found. Available columns: {", ".join(all_columns)}. Please use one of: phone_number, phone, number, mobile'
            }), 400
        
        headers = {
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json"
        }
        
        results = []
        row_number = 0
        
        for row in rows:
            row_number += 1
            phone_number = row.get(phone_column, '').strip()
            customer_name = row.get(name_column, '').strip() if name_column else ''
            
            if not phone_number:
                logger.warning(f"Row {row_number}: Empty phone number, skipping")
                continue
            
            # Clean phone number
            phone_number = clean_phone_number(phone_number)
            
            if not phone_number:
                logger.warning(f"Row {row_number}: Invalid phone number '{row.get('phone_number')}', skipping")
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
            if customer_name:
                payload["customer"]["name"] = customer_name
            
            try:
                if not DEMO_MODE:
                    time.sleep(5)
                logger.info(f"Row {row_number}: Creating call to {phone_number} ({customer_name or 'No name'})...")
                if DEMO_MODE:
                    fake_id = f"demo-{int(time.time())}-{phone_number.lstrip('+')[-4:]}"
                    response = _DemoResponse({'id': fake_id, 'status': 'queued'})
                else:
                    response = requests.post(CREATE_CALL_URL, headers=headers, json=payload)
                
                # Log the response for debugging
                if response.status_code != 201 and response.status_code != 200:
                    try:
                        error_detail = response.json()
                        logger.error(f"  VAPI API Error Response: {error_detail}")
                    except:
                        logger.error(f"  VAPI API Error: {response.text}")
                
                response.raise_for_status()
                call_data = response.json()
                call_id = call_data.get('id')
                
                logger.info(f"  ✓ Call {call_id} created - Status: {call_data.get('status')}")
                
                results.append({
                    'phone': phone_number,
                    'status': 'success',
                    'call_id': call_id,
                    'call_status': call_data.get('status'),
                   
                })
                
                logger.info(f"  ✓ Ready for next call")
                
            except Exception as e:
                logger.error(f"  ✗ Failed to create call to {phone_number}: {e}")
                results.append({
                    'phone': phone_number,
                    'status': 'failed',
                    'error': str(e)
                })
        
        successful = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'failed'])
        
        logger.info("-" * 60)
        logger.info(f"📊 BULK CALL SUMMARY:")
        logger.info(f"   Total processed: {len(results)}")
        logger.info(f"   Successful: {successful}")
        logger.info(f"   Failed: {failed}")
        logger.info("=" * 60)
        
        return jsonify({
            'total': len(results),
            'successful': successful,
            'failed': failed,
            'results': results
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Bulk call processing error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/call-status/<call_id>')
def call_status(call_id):
    """Get status of a specific call"""
    # Demo mode: look the call up in the seed data
    if DEMO_MODE:
        seed_call = find_seed_call(call_id)
        if seed_call:
            return jsonify(seed_call), 200
        return jsonify({'error': 'Call not found'}), 404
    
    headers = {
        "Authorization": f"Bearer {API_TOKEN}"
    }
    
    try:
        response = requests.get(f"{CALL_DETAILS_URL}/{call_id}", headers=headers)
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