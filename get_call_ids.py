import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Load configuration from environment variables
API_TOKEN = os.getenv("VAPI_API_KEY")
BASE_URL = "https://api.vapi.ai/v2/call"

# Validate required environment variables
if not API_TOKEN:
    raise ValueError("VAPI_API_KEY not found in environment variables. Please check your .env file.")

def get_calls_details():
    """
    Fetches all calls from Vapi and extracts selected fields.
    Returns:
        List of dicts with call details.
    """
    headers = {
        "Authorization": f"Bearer {API_TOKEN}"
    }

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
            "combinedRecordingUrl": item.get("recording", {}).get("combinedUrl")
        }
        calls.append(call_data)
    
    return calls

# Example usage
if __name__ == "__main__":
    all_calls = get_calls_details()
    print(f"Total calls fetched: {len(all_calls)}")
    for call in all_calls[:-1]:  
        print(call)



