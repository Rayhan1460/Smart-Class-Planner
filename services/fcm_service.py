import os
import logging
from flask import current_app

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_firebase_app = None

def init_firebase():
    global _firebase_app
    if _firebase_app:
        return True

    try:
        import firebase_admin
        from firebase_admin import credentials

        if firebase_admin._apps:
            _firebase_app = firebase_admin.get_app()
            return True

        cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'firebase_credentials.json')
        cred = None

        if os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            logger.info(f"Firebase credentials loaded from file: {cred_path}")
        elif os.environ.get('FIREBASE_CREDENTIALS_JSON'):
            import json
            cred_dict = json.loads(os.environ.get('FIREBASE_CREDENTIALS_JSON'))
            cred = credentials.Certificate(cred_dict)
            logger.info("Firebase credentials loaded from environment variable")

        if cred:
            _firebase_app = firebase_admin.initialize_app(cred)
            logger.info("Firebase Admin SDK initialized successfully")
            return True
        else:
            logger.warning("No Firebase Admin credentials found. FCM Push Notifications running in fallback/local mode.")
            return False

    except Exception as e:
        logger.error(f"Error initializing Firebase Admin SDK: {e}")
        return False

def send_push_notification(tokens, title, body, data=None):
    """
    Sends FCM web push notification to a list of tokens.
    Deactivates invalid or unregistered tokens automatically.
    Returns (success_count, failure_count).
    """
    if not tokens:
        return 0, 0

    is_fb_initialized = init_firebase()

    if not is_fb_initialized:
        logger.info(f"[PUSH SIMULATION / LOCAL MODE] Title: '{title}' | Body: '{body}' | Target Tokens: {len(tokens)}")
        return len(tokens), 0

    from firebase_admin import messaging

    success_count = 0
    failure_count = 0

    for token_obj in tokens:
        token_str = token_obj.token if hasattr(token_obj, 'token') else str(token_obj)
        
        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body
            ),
            data=data or {},
            token=token_str,
            webpush=messaging.WebpushConfig(
                notification=messaging.WebpushNotification(
                    title=title,
                    body=body,
                    icon='/static/icons/icon-192.png',
                    badge='/static/icons/icon-192.png'
                )
            )
        )

        try:
            response = messaging.send(message)
            logger.info(f"Successfully sent FCM notification. Message ID: {response}")
            success_count += 1
        except messaging.UnregisteredError:
            logger.warning(f"FCM token is unregistered/expired: {token_str[:20]}...")
            if hasattr(token_obj, 'is_active'):
                token_obj.is_active = False
            failure_count += 1
        except Exception as e:
            logger.error(f"Failed to send FCM notification to token {token_str[:20]}...: {e}")
            failure_count += 1

    return success_count, failure_count
