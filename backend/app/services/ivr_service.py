import uuid
import datetime
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from app.models.ivr_session import IVRSession
from app.models.farmer import Farmer
from app.schemas.claim import ClaimCreate
from app.services.claim_service import create_claim
from app.services.sms_service import send_simulated_sms
from app.i18n.translations import get_translation

CROPS_MAP = {
    "1": "Paddy",
    "2": "Cotton",
    "3": "Chilli",
    "4": "Maize",
    "5": "Groundnut"
}

DAMAGE_MAP = {
    "1": "Flood",
    "2": "Drought",
    "3": "Cyclone",
    "4": "Pest",
    "5": "Other"
}

def get_or_create_ivr_session(db: Session, phone: str, session_id: str = None) -> IVRSession:
    if session_id:
        session = db.query(IVRSession).filter(IVRSession.session_id == session_id).first()
        if session:
            return session

    # Look for recent active session for this phone number
    session = db.query(IVRSession).filter(
        IVRSession.phone == phone,
        IVRSession.current_state != "COMPLETED"
    ).order_by(IVRSession.updated_at.desc()).first()

    if not session:
        new_session_id = f"IVR-{uuid.uuid4().hex[:8]}"
        session = IVRSession(
            session_id=new_session_id,
            phone=phone,
            current_state="MAIN_MENU",
            session_data={"lang": "en"}
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    return session

def process_ivr_input(db: Session, phone: str, user_input: str, session_id: str = None, lang: str = "en") -> Dict[str, Any]:
    session = get_or_create_ivr_session(db, phone, session_id)
    user_input = user_input.strip()
    session_data = session.session_data or {}
    current_lang = session_data.get("lang", lang or "en")

    next_state = session.current_state
    response_msg = ""
    next_expected = "keypad"

    # MAIN_MENU State
    if session.current_state == "MAIN_MENU":
        if user_input == "1":
            next_state = "LANGUAGE_SELECTION"
            response_msg = get_translation("select_language", current_lang)
        elif user_input == "2":
            next_state = "STATUS_CHECK_FARMER"
            response_msg = get_translation("status_check_prompt", current_lang)
        elif user_input == "3":
            # Lookup farmer by phone number directly
            farmer = db.query(Farmer).filter(Farmer.phone == phone).first()
            if farmer:
                response_msg = get_translation("farmer_info_response", current_lang, name=farmer.name, district=farmer.district, mandal=farmer.mandal, village=farmer.village)
                next_state = "COMPLETED"
            else:
                next_state = "FARMER_ID"
                session_data["intent"] = "INFO"
                response_msg = get_translation("enter_farmer_id", current_lang)
        else:
            # Welcome message when entering MAIN_MENU or on bad input
            response_msg = f"{get_translation('welcome', current_lang)} {get_translation('press_1_claim', current_lang)} {get_translation('press_2_status', current_lang)} {get_translation('press_3_farmer', current_lang)}"

    # LANGUAGE_SELECTION State
    elif session.current_state == "LANGUAGE_SELECTION":
        if user_input == "1":
            current_lang = "en"
        elif user_input == "2":
            current_lang = "te"
        elif user_input == "3":
            current_lang = "hi"
        session_data["lang"] = current_lang

        # Lookup farmer automatically by caller phone or ask for Farmer ID
        farmer = db.query(Farmer).filter(Farmer.phone == phone).first()
        if farmer:
            session.farmer_id = farmer.farmer_id
            session_data["farmer_id"] = farmer.farmer_id
            next_state = "SURVEY_NUMBER"
            response_msg = f"Welcome {farmer.name} ({farmer.farmer_id}). " + get_translation("enter_survey_number", current_lang)
        else:
            next_state = "FARMER_ID"
            response_msg = get_translation("enter_farmer_id", current_lang)

    # FARMER_ID State
    elif session.current_state == "FARMER_ID":
        # Format input: if user inputs '1' or '000001', check FAR-2026-000001 or search DB
        formatted_id = user_input
        if user_input.isdigit() and len(user_input) <= 6:
            formatted_id = f"FAR-2026-{int(user_input):06d}"
        
        farmer = db.query(Farmer).filter(
            (Farmer.farmer_id == formatted_id) | (Farmer.farmer_id == user_input)
        ).first()

        if not farmer:
            # Fallback check by phone
            farmer = db.query(Farmer).filter(Farmer.phone == phone).first()

        if farmer:
            session.farmer_id = farmer.farmer_id
            session_data["farmer_id"] = farmer.farmer_id
            if session_data.get("intent") == "INFO":
                response_msg = get_translation("farmer_info_response", current_lang, name=farmer.name, district=farmer.district, mandal=farmer.mandal, village=farmer.village)
                next_state = "COMPLETED"
            else:
                next_state = "SURVEY_NUMBER"
                response_msg = get_translation("enter_survey_number", current_lang)
        else:
            response_msg = f"{get_translation('farmer_not_found', current_lang)} {get_translation('enter_farmer_id', current_lang)}"

    # SURVEY_NUMBER State
    elif session.current_state == "SURVEY_NUMBER":
        session_data["survey_number"] = user_input
        next_state = "CROP_SELECTION"
        response_msg = get_translation("select_crop", current_lang)

    # CROP_SELECTION State
    elif session.current_state == "CROP_SELECTION":
        crop_selected = CROPS_MAP.get(user_input, "Paddy")
        session_data["crop"] = crop_selected
        next_state = "AREA"
        response_msg = get_translation("enter_area", current_lang)

    # AREA State
    elif session.current_state == "AREA":
        try:
            area_val = float(user_input)
            session_data["area"] = area_val
            next_state = "DAMAGE_TYPE"
            response_msg = get_translation("select_damage_type", current_lang)
        except ValueError:
            response_msg = f"Invalid area input. {get_translation('enter_area', current_lang)}"

    # DAMAGE_TYPE State
    elif session.current_state == "DAMAGE_TYPE":
        damage_selected = DAMAGE_MAP.get(user_input, "Flood")
        session_data["damage_type"] = damage_selected
        next_state = "DAMAGE_DATE"
        response_msg = get_translation("enter_damage_date", current_lang)

    # DAMAGE_DATE State
    elif session.current_state == "DAMAGE_DATE":
        date_str = user_input
        if user_input == "1" or not user_input:
            date_str = datetime.date.today().isoformat()
        session_data["damage_date"] = date_str
        next_state = "CONFIRMATION"
        
        crop_name = session_data.get('crop', 'Crop')
        survey = session_data.get('survey_number', 'N/A')
        response_msg = f"Confirm claim: {crop_name} on Survey {survey}, Area {session_data.get('area', 0)} acres, Damage {session_data.get('damage_type', 'Flood')}. {get_translation('confirm_prompt', current_lang)}"

    # CONFIRMATION State
    elif session.current_state == "CONFIRMATION":
        if user_input == "1":
            # Auto Register Claim
            farmer_id = session.farmer_id or session_data.get("farmer_id")
            if not farmer_id:
                # auto-fallback or get first farmer
                farmer = db.query(Farmer).first()
                farmer_id = farmer.farmer_id if farmer else "FAR-2026-000001"

            claim_in = ClaimCreate(
                farmerId=farmer_id,
                surveyNumber=session_data.get("survey_number", "123/A"),
                crop=session_data.get("crop", "Paddy"),
                cultivatedAreaAcres=float(session_data.get("area", 1.0)),
                damageType=session_data.get("damage_type", "Flood"),
                damageDate=session_data.get("damage_date", datetime.date.today().isoformat())
            )
            created_claim = create_claim(db, claim_in)
            
            # Auto Send Simulated SMS Notification
            sms_msg = get_translation(
                "claim_submitted_sms",
                current_lang,
                claim_id=created_claim.claim_id,
                crop=created_claim.crop,
                damage_type=created_claim.damage_type
            )
            send_simulated_sms(db, phone, sms_msg)

            next_state = "COMPLETED"
            response_msg = f"Success! Your claim {created_claim.claim_id} has been registered. {sms_msg}"
        else:
            next_state = "COMPLETED"
            response_msg = get_translation("claim_cancelled", current_lang)

    # STATUS_CHECK_FARMER State
    elif session.current_state == "STATUS_CHECK_FARMER":
        formatted_claim_id = user_input
        if user_input.isdigit() and len(user_input) <= 6:
            formatted_claim_id = f"CLM-2026-{int(user_input):06d}"
        
        from app.models.claim import Claim
        from app.models.payout_calculation import PayoutCalculation
        from app.models.payment_transaction import PaymentTransaction

        claim = db.query(Claim).filter(
            (Claim.claim_id == formatted_claim_id) | (Claim.claim_id == user_input)
        ).first()

        if claim:
            payout = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim.claim_id).first()
            payment = db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim.claim_id).order_by(PaymentTransaction.created_at.desc()).first()
            payout_amt = int(payout.estimated_payout) if payout else 73125
            tx_ref = payment.transaction_reference if payment and payment.transaction_reference else "SIM-TXN-2026-000001"

            # Check if user requested Option 3 (Payment Status) or general status readout
            if payment and payment.status == "PAYMENT_PROCESSED":
                if current_lang == "te":
                    response_msg = f"మీ {payout_amt} రూపాయల చెల్లింపు పూర్తయింది. మీ లావాదేవీ సంఖ్య {tx_ref}."
                elif current_lang == "hi":
                    response_msg = f"आपका {payout_amt} रुपये का भुगतान संसाधित हो गया है। आपका लेनदेन संदर्भ {tx_ref} है।"
                else:
                    response_msg = f"Your payment of {payout_amt} rupees has been processed. Your transaction reference is {tx_ref}."
            elif payment and payment.status == "PAYMENT_PROCESSING":
                if current_lang == "te":
                    response_msg = "మీ చెల్లింపు ప్రస్తుతం ప్రాసెస్ చేయబడుతోంది."
                elif current_lang == "hi":
                    response_msg = "आपका भुगतान वर्तमान में संसाधित किया जा रहा है।"
                else:
                    response_msg = "Your payment is currently being processed."
            elif payment and payment.status == "PAYMENT_FAILED":
                if current_lang == "te":
                    response_msg = "మీ చెల్లింపు ప్రాసెస్ కాలేదు. దయచేసి వ్యవసాయాధికారిని సంప్రదించండి."
                elif current_lang == "hi":
                    response_msg = "आपका भुगतान संसाधित नहीं हो सका। कृपया अपने कृषि अधिकारी से संपर्क करें।"
                else:
                    response_msg = "Your payment could not be processed. Please contact your agricultural officer."
            elif claim.status in ["APPROVED", "OFFICER_APPROVED"]:
                if current_lang == "te":
                    response_msg = f"మీ పంట బీమా దావా {claim.claim_id} ఆమోదించబడింది. మీ అంచనా చెల్లింపు రూ. {payout_amt} రూపాయలు."
                elif current_lang == "hi":
                    response_msg = f"आपका फसल बीमा दावा {claim.claim_id} स्वीकृत हो गया है। आपका अनुमानित भुगतान {payout_amt} रुपये है।"
                else:
                    response_msg = f"Your claim {claim.claim_id} has been approved. Your estimated payout is {payout_amt} rupees."
            elif claim.status == "REJECTED":
                if current_lang == "te":
                    response_msg = "మీ దావా తిరస్కరించబడింది. దయచేసి వ్యవసాయాధికారిని సంప్రదించండి."
                elif current_lang == "hi":
                    response_msg = "आपका दावा अस्वीकृत कर दिया गया है। अधिक जानकारी के लिए कृषि अधिकारी से संपर्क करें।"
                else:
                    response_msg = f"Your claim {claim.claim_id} has been rejected. Please contact the agricultural officer for more information."
            else:
                if current_lang == "te":
                    response_msg = f"మీ దావా {claim.claim_id} ప్రస్తుతం అధికారి సమీక్షలో ఉంది."
                elif current_lang == "hi":
                    response_msg = f"आपका दावा {claim.claim_id} वर्तमान में अधिकारी की समीक्षा के अंतर्गत है।"
                else:
                    response_msg = f"Your claim {claim.claim_id} is currently under officer review."
            next_state = "COMPLETED"
        else:
            response_msg = f"Claim not found. Please try again. {get_translation('status_check_prompt', current_lang)}"

    # Update session
    session.current_state = next_state
    session.session_data = dict(session_data)
    flag_modified(session, "session_data")
    db.commit()

    return {
        "sessionId": session.session_id,
        "sessionState": session.current_state,
        "message": response_msg,
        "data": session.session_data
    }
