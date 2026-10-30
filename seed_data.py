"""Seed data for the AI Calling Management System.

Provides 500 realistic demo call records so every section, feature and page of
the frontend has data to render:

- Dashboard: total/completed/failed calls, status + end-reason charts,
  success rate, costs, durations, recent calls table, performance insights.
- Call Records: table rows and the Conversation / Summary / Transcript /
  Stats modals.
- Calling page: the Call Queue Monitor (active, queued, completed stats and
  the recent calls list).

Data is generated relative to "now" (spread over the last 72 hours) and is
deterministic, so the demo always looks current and consistent.
"""

import random
from datetime import datetime, timedelta, timezone

ASSISTANT_ID_SEED = "seed-assistant-0001-aiva-receptionist"

_NOW = datetime.now(timezone.utc)

# Deterministic data across restarts
_rng = random.Random(2026)


def _iso(seconds_ago):
    """Return an ISO timestamp N seconds before now, VAPI style (Z suffix)."""
    dt = _NOW - timedelta(seconds=seconds_ago)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _messages_from_transcript(transcript):
    """Convert 'AI:' / 'User:' transcript lines into VAPI-style messages."""
    messages = []
    for line in transcript.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("AI:"):
            messages.append({"message": line[3:].strip(), "role": "bot"})
        elif line.startswith("User:"):
            messages.append({"message": line[5:].strip(), "role": "user"})
    return messages


def _make_call(
    id_,
    phone,
    name,
    started_seconds_ago,
    duration_seconds,
    cost,
    status,
    ended_reason,
    transcript,
    summary,
    recording_url=False,
):
    """Build a single call record matching the exact shape the frontend expects."""
    started = _iso(started_seconds_ago)
    ended = _iso(started_seconds_ago - duration_seconds) if status == "ended" or status == "failed" else None
    rec = f"https://cdn.vapi.ai/recordings/{id_}.wav" if recording_url else None
    return {
        "id": id_,
        "assistantId": ASSISTANT_ID_SEED,
        "startedAt": started if status != "queued" else None,
        "endedAt": ended,
        "transcript": transcript,
        "recordingUrl": rec,
        "summary": summary,
        "cost": cost,
        "assistant": {"id": ASSISTANT_ID_SEED, "name": "Aiva", "provider": "11labs"},
        "phoneNumber": phone,
        "status": status,
        "endedReason": ended_reason if status in ("ended", "failed") else None,
        "messages": _messages_from_transcript(transcript) if transcript else [],
        "combinedRecordingUrl": (rec.replace(".wav", "-combined.wav")) if rec else None,
        # Extra convenience fields consumed by the frontend
        "customer": {"number": phone, "name": name},
        "duration_seconds": duration_seconds,
    }


# ---------------------------------------------------------------------------
# Detailed, hand-written conversations (used verbatim in the seed set)
# ---------------------------------------------------------------------------

_DETAILED_CALLS = [
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e501",
        "+12125550142", "Sarah Mitchell", 12 * 60, 184, 0.0872,
        "ended", "assistant-ended-call",
        """
AI: Hi Sarah, this is Aiva calling on behalf of Apex Dental Care. How are you today?
User: I'm fine, thanks. What's this about?
AI: We're offering new patients a free consultation and teeth cleaning this month. Would you be interested in booking a slot this week?
User: Actually yes, I've been meaning to find a dentist since I moved here.
AI: Wonderful. We have openings Thursday at 2 PM or Friday at 10:30 AM. Which works better for you?
User: Thursday at 2 works.
AI: Perfect, you're booked for Thursday at 2 PM at our downtown office, 450 Lexington Ave. You'll receive a confirmation text shortly. Anything else I can help with?
User: No, that's great. Thank you!
AI: You're welcome, Sarah. Have a great day!
""",
        "Patient booked a free consultation for Thursday 2:00 PM at the downtown office. New patient, recently relocated. Confirmation text sent.",
        recording_url=True,
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e502",
        "+13125550198", "James Rodriguez", 47 * 60, 142, 0.0698,
        "ended", "customer-ended-call",
        """
AI: Hello, this is Aiva from Summit Solar. Do you have a minute to talk about reducing your electricity bill?
User: Sure, I've seen those panels around. What's the deal?
AI: Homeowners in your area are saving an average of 40 percent on their monthly bills. Is your home owner-occupied?
User: Yes, I own it. Roof is about 8 years old though.
AI: That's usually fine for installation. I can schedule a free assessment - would Saturday morning or Wednesday evening be better?
User: Wednesday evening is better, after 6.
AI: Done - Wednesday at 6:30 PM. Our specialist Michael will call before arriving. Thanks for your time, James!
""",
        "Booked solar assessment for Wednesday 6:30 PM. Roof is 8 years old - noted for installer. Homeowner-owned property.",
        recording_url=True,
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e503",
        "+14155550117", "Emily Chen", 92 * 60, 221, 0.1043,
        "ended", "assistant-ended-call",
        """
AI: Good afternoon, may I speak with Emily Chen please?
User: This is Emily.
AI: Hi Emily, I'm Aiva calling from Lakeside Family Practice. We noticed you're due for your annual wellness check-up.
User: Oh right, I keep forgetting to schedule that.
AI: No problem at all. We have availability next Tuesday at 9 AM or Wednesday at 4 PM. Would either work?
User: Tuesday morning works.
AI: Excellent. You're scheduled for Tuesday at 9 AM with Dr. Patel. Please bring your insurance card and arrive 10 minutes early for paperwork.
User: Will do, thanks for calling.
AI: Of course! Take care, Emily.
""",
        "Annual wellness check-up scheduled for Tuesday 9:00 AM with Dr. Patel. Patient advised to bring insurance card and arrive early.",
        recording_url=True,
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e504",
        "+16175550163", "Michael O'Brien", 140 * 60, 96, 0.0491,
        "ended", "customer-ended-call",
        """
AI: Hi Michael, Aiva here from City Auto Group. Your vehicle's annual service is due this month - would you like to book an appointment?
User: How much is the basic service?
AI: The standard service package is $89 and includes an oil change, tire rotation and a 30-point inspection.
User: Alright, book me in for Saturday.
AI: Sure, we have Saturday slots at 9 AM or 1 PM.
User: 9 AM.
AI: All set - Saturday at 9 AM. We'll text you a reminder the day before. Have a great day!
""",
        "Vehicle service booked for Saturday 9:00 AM, standard $89 package (oil change, tire rotation, inspection). Reminder text scheduled.",
        recording_url=True,
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e505",
        "+17205550109", "Priya Natarajan", 215 * 60, 168, 0.0785,
        "ended", "assistant-ended-call",
        """
AI: Hello, this is Aiva calling from BrightPath Tutoring. We're enrolling students for the spring semester. Is this a good time?
User: Sure, I have my son with me who needs math help.
AI: Great to hear. What grade is he in currently?
User: He's in 9th grade, struggling with algebra.
AI: We have experienced algebra tutors available. Sessions are twice a week, one hour each. Would you like a free assessment session first?
User: Yes, that sounds good.
AI: Perfect. Our coordinator will reach out within 24 hours to arrange the assessment. Thank you for your time, Priya!
""",
        "Interested in algebra tutoring for 9th-grade son. Free assessment session requested; coordinator to follow up within 24 hours.",
        recording_url=True,
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e506",
        "+13055550171", "David Thompson", 305 * 60, 74, 0.0382,
        "ended", "voicemail-reached",
        """
AI: Hi David, this is Aiva from GreenLeaf Landscaping. We're offering 20 percent off the first lawn care package for new customers this month. Please call us back at 555-0170 to take advantage of the offer. Thank you!
""",
        "Voicemail: left promotional message about 20% new-customer discount. Callback requested.",
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e507",
        "+14805550123", "Karen Williams", 420 * 60, 41, 0.0231,
        "ended", "customer-did-not-give-utterance",
        """
AI: Hi Karen, this is Aiva from Skyline Fitness. We're offering a free week trial at our new downtown location. Are you interested?
User: ...
AI: Hello? Are you still there?
AI: I'll try calling again some other time. Have a great day!
""",
        "No response from recipient despite two prompts. Call ended; retry recommended in 3-5 days.",
    ),
    _make_call(
        "6f1c2a9e-4b7d-4e3a-9c21-a1b2c3d4e508",
        "+12065550188", "Robert Kim", 530 * 60, 58, 0.0312,
        "ended", "customer-ended-call",
        """
AI: Good morning, may I speak with Robert Kim? This is Aiva calling from Meridian Insurance about renewing your auto policy.
User: Not interested, please remove me from your list.
AI: Understood, I'll add you to our do-not-call list right away. Sorry for the interruption, and have a nice day.
""",
        "Recipient declined and requested removal from the call list. Added to do-not-call registry.",
    ),
]

# ---------------------------------------------------------------------------
# Pools used to generate the remaining calls
# ---------------------------------------------------------------------------

_FIRST_NAMES = [
    "Ava", "Liam", "Noah", "Mia", "Ethan", "Zoe", "Lucas", "Grace", "Mason", "Ruby",
    "Logan", "Hannah", "Jack", "Ella", "Owen", "Chloe", "Leo", "Lily", "Henry", "Maya",
    "Carter", "Nora", "Julian", "Ivy", "Miles", "Hazel", "Felix", "Aurora", "Oscar", "Willow",
    "Simon", "Clara", "Victor", "Daisy", "Hugo", "Freya", "Arthur", "Iris", "Theo", "Jade",
]

_LAST_NAMES = [
    "Anderson", "Brooks", "Carter", "Delgado", "Ellison", "Foster", "Grant", "Hayes",
    "Ibrahim", "Jensen", "Kowalski", "Lindqvist", "Morgan", "Novak", "Okafor", "Price",
    "Quinn", "Rivera", "Sullivan", "Tanaka", "Ueda", "Vargas", "Whitfield", "Xu", "Young",
    "Zhang", "Alvarez", "Bennett", "Castillo", "Dawson", "Everett", "Fleming", "Gallagher",
    "Hoffman", "Iqbal", "Jimenez", "Kennedy", "Lawson", "Moreau", "Nakamura",
]

# (company, pitch line, booking sentence, summary template)
_SCENARIOS = [
    ("Apex Dental Care", "new patients get a free consultation and cleaning this month",
     "booked you for {day} at {time}",
     "{first} booked a free consultation for {day} {time}. New patient enquiry, confirmation text sent."),
    ("Summit Solar", "homeowners in your area save an average of 40 percent on electricity",
     "scheduled a free assessment for {day} at {time}",
     "{first} booked a solar assessment for {day} {time}. Owner-occupied home, roof age noted for installer."),
    ("Lakeside Family Practice", "you are due for your annual wellness check-up",
     "scheduled your check-up for {day} at {time} with Dr. Patel",
     "Wellness check-up scheduled for {day} {time} with Dr. Patel. Reminder text sent."),
    ("Skyline Fitness", "we are offering a free one-week trial at the new downtown location",
     "reserved your free trial pass for {day} at {time}",
     "{first} reserved a free trial pass for {day} {time}. Tour with a membership advisor included."),
    ("City Auto Group", "your vehicle's annual service is due this month",
     "booked your service for {day} at {time}",
     "Vehicle service booked for {day} {time}. Standard $89 package with oil change and inspection."),
    ("BrightPath Tutoring", "we are enrolling students for the spring semester",
     "arranged a free assessment session for {day} at {time}",
     "{first} requested a tutoring assessment for {day} {time}. Coordinator to follow up within 24 hours."),
    ("Meridian Insurance", "you could save up to 30 percent by bundling home and auto policies",
     "arranged a callback from a licensed agent on {day} at {time}",
     "Insurance quote follow-up scheduled for {day} {time}. Interested in bundling home and auto."),
    ("GreenLeaf Landscaping", "new customers get 20 percent off their first lawn care package",
     "booked a lawn evaluation visit for {day} at {time}",
     "Lawn evaluation booked for {day} {time}. 20% new-customer discount applied to quote."),
    ("Harbor Mortgage Group", "current refinance rates are the lowest we have seen this year",
     "arranged a rate review call for {day} at {time}",
     "Refinance rate review scheduled for {day} {time}. Loan officer Ada to call with current options."),
    ("Vista Travel Club", "members get exclusive resort rates this season",
     "reserved a resort preview call for {day} at {time}",
     "{first} booked a resort preview call for {day} {time}. Interested in family packages."),
]

_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
_TIMES = ["9:00 AM", "10:30 AM", "12:00 PM", "1:30 PM", "3:00 PM", "4:30 PM", "6:00 PM"]

_END_REASONS_ENGAGED = ["assistant-ended-call", "customer-ended-call"]
_END_REASONS_UNENGAGED = [
    "voicemail-reached",
    "customer-did-not-give-utterance",
    "silence-timed-out",
]
_END_REASONS_FAILED = ["customer-busy", "customer-did-not-answer", "failed-callback"]

_VOICEMAIL_SCRIPT = (
    "AI: Hi {first}, this is Aiva calling from {company}. {pitch}. "
    "Please call us back to take advantage of the offer. Thank you!"
)


def _gen_transcript(first, company, pitch, day, time_):
    """Build a realistic 8-12 line conversation for an engaged call."""
    return f"""
AI: Hello, may I speak with {first}?
User: Yes, speaking. Who's this?
AI: Hi {first}, this is Aiva calling from {company}. {pitch[0].upper() + pitch[1:]}. Do you have a minute?
User: Maybe, what's the catch?
AI: No catch - we're reaching out to people in your area with this month's offer. Would you like to hear the details?
User: Go ahead.
AI: Great. We can {('book you in')} on {day} at {time_}, and there's no obligation. Shall I lock that in?
User: Alright, let's do it.
AI: Done - you're set for {day} at {time_}. We'll send a confirmation text with all the details. Anything else I can help with?
User: No, that's everything.
AI: Perfect. Thanks for your time, {first}, and have a great day!
"""


def _phone():
    area = _rng.choice([212, 312, 415, 617, 720, 305, 480, 206, 917, 469, 404, 858, 214, 734, 650, 303, 512, 646])
    return f"+1{area}{_rng.randint(200, 999)}{_rng.randint(0, 9999):04d}"


def _name(used):
    while True:
        name = f"{_rng.choice(_FIRST_NAMES)} {_rng.choice(_LAST_NAMES)}"
        if name not in used:
            used.add(name)
            return name


def _generated_calls(count):
    """Generate the bulk of the seed dataset spread over the last 72 hours."""
    calls = []
    used_names = set()

    n_in_progress = 14
    n_queued = 14
    n_failed = 12
    n_ended = count - n_in_progress - n_queued - n_failed
    n_engaged = int(n_ended * 0.68)

    ids = iter(range(1, count + 1))

    def next_id():
        return f"6f1c2a9e-4b7d-4e3a-9c21-{next(ids):012d}"

    # --- Ended, engaged conversations -------------------------------------
    for _ in range(n_engaged):
        first_full = _name(used_names)
        first = first_full.split()[0]
        company, pitch, _, summary_tpl = _rng.choice(_SCENARIOS)
        day = _rng.choice(_DAYS)
        time_ = _rng.choice(_TIMES)
        duration = _rng.randint(75, 240)
        calls.append(_make_call(
            next_id(), _phone(), first_full,
            _rng.randint(3 * 60, 72 * 60 * 60), duration, round(_rng.uniform(0.045, 0.115), 4),
            "ended", _rng.choice(_END_REASONS_ENGAGED),
            _gen_transcript(first, company, pitch, day, time_).strip(),
            summary_tpl.format(first=first, day=day, time=time_),
            recording_url=True,
        ))

    # --- Ended, unengaged (voicemail / no utterance / silence) -------------
    for _ in range(n_ended - n_engaged):
        first_full = _name(used_names)
        first = first_full.split()[0]
        company, pitch, _, _summary_tpl = _rng.choice(_SCENARIOS)
        reason = _rng.choice(_END_REASONS_UNENGAGED)
        duration = _rng.randint(25, 75)
        if reason == "voicemail-reached":
            transcript = _VOICEMAIL_SCRIPT.format(first=first, company=company, pitch=pitch)
            summary = f"Voicemail: left a message about {company.split()[0].lower()} offer. Callback requested."
        else:
            transcript = (
                f"AI: Hello, may I speak with {first}? This is Aiva from {company}.\n"
                f"AI: Are you still there?\n"
                f"AI: I'll try again some other time. Have a great day!"
            )
            summary = "No response from recipient. Call ended; retry recommended in 3-5 days."
        calls.append(_make_call(
            next_id(), _phone(), first_full,
            _rng.randint(3 * 60, 72 * 60 * 60), duration, round(_rng.uniform(0.02, 0.04), 4),
            "ended", reason, transcript, summary,
        ))

    # --- Failed calls ------------------------------------------------------
    for _ in range(n_failed):
        first_full = _name(used_names)
        calls.append(_make_call(
            next_id(), _phone(), first_full,
            _rng.randint(3 * 60, 72 * 60 * 60), _rng.randint(8, 20),
            round(_rng.uniform(0.003, 0.005), 4),
            "failed", _rng.choice(_END_REASONS_FAILED), None, None,
        ))

    # --- Live traffic: in-progress + queued --------------------------------
    for _ in range(n_in_progress):
        first_full = _name(used_names)
        first = first_full.split()[0]
        seconds_ago = _rng.randint(10, 180)
        calls.append(_make_call(
            next_id(), _phone(), first_full,
            seconds_ago, _rng.randint(10, seconds_ago),
            round(_rng.uniform(0.005, 0.02), 4),
            "in-progress", None,
            f"AI: Hi, may I speak with {first}?\nUser: Yes, speaking.",
            None,
        ))
    for _ in range(n_queued):
        first_full = _name(used_names)
        calls.append(_make_call(
            next_id(), _phone(), first_full,
            0, 0, 0.0, "queued", None, None, None,
        ))

    # Newest first
    calls.sort(key=lambda c: c.get("startedAt") or "", reverse=True)
    return calls


def get_seed_calls():
    """Return 500 demo calls, newest first (8 detailed + 492 generated)."""
    return _DETAILED_CALLS + _generated_calls(500 - len(_DETAILED_CALLS))


def find_seed_call(call_id):
    """Return a single seed call by id, or None."""
    for call in get_seed_calls():
        if call["id"] == call_id:
            return call
    return None
