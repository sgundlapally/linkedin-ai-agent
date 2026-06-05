import os
import urllib.request
import urllib.parse
import urllib.error
import base64
import logging

def send_whatsapp_message(message: str) -> bool:
    account_sid  = os.environ["TWILIO_ACCOUNT_SID"]
    auth_token   = os.environ["TWILIO_AUTH_TOKEN"]
    from_number  = os.environ["TWILIO_WHATSAPP_FROM"]
    to_number    = os.environ["YOUR_WHATSAPP_NUMBER"]

    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"

    data = urllib.parse.urlencode({
        "From": from_number,
        "To":   to_number,
        "Body": message
    }).encode("utf-8")

    credentials = base64.b64encode(f"{account_sid}:{auth_token}".encode()).decode()

    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            logging.info(f"WhatsApp message sent. Status: {resp.status}")
            return True
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        logging.error(f"Twilio error {e.code}: {body}")
        return False
