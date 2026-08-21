# App Translation Dictionaries for IVR and SMS response text

TRANSLATIONS = {
    "en": {
        "welcome": "Welcome to Crop Insurance Service for Andhra Pradesh.",
        "press_1_claim": "Press 1 to register a new crop insurance claim.",
        "press_2_status": "Press 2 to check claim status.",
        "press_3_farmer": "Press 3 for farmer information.",
        "invalid_option": "Invalid option selected. Please try again.",
        "select_language": "Select language: 1 for English, 2 for Telugu, 3 for Hindi.",
        "enter_farmer_id": "Please enter your 6-digit numerical sequence of your Farmer ID (e.g. 000001 for FAR-2026-000001).",
        "farmer_not_found": "Farmer ID not found. Please register on the web or try again.",
        "enter_survey_number": "Enter your land survey number (e.g. 123/4).",
        "select_crop": "Select crop: 1=Paddy, 2=Cotton, 3=Chilli, 4=Maize, 5=Groundnut.",
        "enter_area": "Enter cultivated area in acres (e.g., 5.2).",
        "select_damage_type": "Select damage type: 1=Flood, 2=Drought, 3=Cyclone, 4=Pest, 5=Other.",
        "enter_damage_date": "Enter date of damage in YYYY-MM-DD format (or 1 for Today).",
        "confirm_prompt": "Press 1 to Confirm claim submission, 2 to Cancel.",
        "claim_submitted_sms": "Dear Farmer, your claim {claim_id} for {crop} ({damage_type} damage) has been successfully registered. Status: REGISTERED.",
        "claim_cancelled": "Claim creation cancelled.",
        "status_check_prompt": "Please enter your Claim ID number (e.g., 000001).",
        "claim_status_response": "Your Claim {claim_id} for crop {crop} is currently: {status}.",
        "farmer_info_response": "Farmer Name: {name}, District: {district}, Mandal: {mandal}, Village: {village}."
    },
    "te": {
        "welcome": "ఆంధ్రప్రదేశ్ పంట బీమా సేవకు స్వాగతం.",
        "press_1_claim": "కొత్త పంట బీమా దాటవేత నమోదు చేయడానికి 1 నొక్కండి.",
        "press_2_status": "క్లెయిమ్ స్థితిని తనిఖీ කිරීමට 2 నొక్కండి.",
        "press_3_farmer": "రైతు సమాచారం కోసం 3 నొక్కండి.",
        "invalid_option": "చెల్లుబాటు లేని ఎంపిక. దయచేసి మళ్లీ ప్రయత్నించండి.",
        "select_language": "భాషను ఎంచుకోండి: 1 ఇంగ్లీష్, 2 తెలుగు, 3 హిందీ.",
        "enter_farmer_id": "దయచేసి మీ రైతు ID నంబర్‌ను నమోదు చేయండి.",
        "farmer_not_found": "రైతు ID కనుగొనబడలేదు. దయచేసి వెబ్‌సైట్‌లో నమోదు చేసుకోండి.",
        "enter_survey_number": "మీ భూమి సర్వే నంబర్‌ను నమోదు చేయండి.",
        "select_crop": "పంటను ఎంచుకోండి: 1=వరి, 2=ప్రత్తి, 3=మిర్చి, 4=మొక్కజొన్న, 5=వేరుశనగ.",
        "enter_area": "సాగు విస్తీర్ణాన్ని ఎకరాల్లో నమోదు చేయండి.",
        "select_damage_type": "నష్టం రకాన్ని ఎంచుకోండి: 1=వరద, 2=అనావృష్టి, 3=తుఫాను, 4=కీటకాలు, 5=ఇతర.",
        "enter_damage_date": "నష్టం జరిగిన తేదీని YYYY-MM-DD ఫార్మాట్‌లో నమోదు చేయండి.",
        "confirm_prompt": "సమర్పణను నిర్ధారించడానికి 1 నొక్కండి, రద్దు చేయడానికి 2 నొక్కండి.",
        "claim_submitted_sms": "ప్రియమైన రైతు, మీ క్లెయిమ్ {claim_id} విజయవంతంగా నమోదైంది. స్థితి: REGISTERED.",
        "claim_cancelled": "క్లెయిమ్ నమోదు రద్దు చేయబడింది.",
        "status_check_prompt": "దయచేసి మీ క్లెయిమ్ ID నంబర్‌ను నమోదు చేయండి.",
        "claim_status_response": "మీ క్లెయిమ్ {claim_id} యొక్క ప్రస్తుత స్థితి: {status}.",
        "farmer_info_response": "రైతు పేరు: {name}, జిల్లా: {district}, మండలం: {mandal}."
    },
    "hi": {
        "welcome": "आंध्र प्रदेश फसल बीमा सेवा में आपका स्वागत है।",
        "press_1_claim": "नया फसल बीमा दावा पंजीकृत करने के लिए 1 दबाएं।",
        "press_2_status": "दावा स्थिति की जांच के लिए 2 दबाएं।",
        "press_3_farmer": "किसान जानकारी के लिए 3 दबाएं।",
        "invalid_option": "अमान्य विकल्प। कृपया पुन: प्रयास करें।",
        "select_language": "भाषा चुनें: 1 अंग्रेजी, 2 तेलुगु, 3 हिंदी।",
        "enter_farmer_id": "कृपया अपना किसान आईडी दर्ज करें।",
        "farmer_not_found": "किसान आईडी नहीं मिला।",
        "enter_survey_number": "अपना भूमि सर्वेक्षण नंबर दर्ज करें।",
        "select_crop": "फसल चुनें: 1=धान, 2=कपास, 3=मिर्च, 4=मक्का, 5=मूंगफली।",
        "enter_area": "खेती का क्षेत्रफल एकड़ में दर्ज करें।",
        "select_damage_type": "क्षति का प्रकार चुनें: 1=बाढ़, 2=सूखा, 3=तूफान, 4=कीट, 5=अन्य।",
        "enter_damage_date": "क्षति की तारीख दर्ज करें।",
        "confirm_prompt": "पुष्टि के लिए 1 दबाएं, रद्द करने के लिए 2 दबाएं।",
        "claim_submitted_sms": "प्रिय किसान, आपका दावा {claim_id} सफलतापूर्वक दर्ज किया गया है। स्थिति: REGISTERED.",
        "claim_cancelled": "दावा पंजीकरण रद्द किया गया।",
        "status_check_prompt": "कृपया अपना दावा आईडी दर्ज करें।",
        "claim_status_response": "आपके दावे {claim_id} की वर्तमान स्थिति है: {status}।",
        "farmer_info_response": "किसान का नाम: {name}, जिला: {district}."
    }
}

def get_translation(key: str, lang: str = "en", **kwargs) -> str:
    lang_dict = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    template = lang_dict.get(key, TRANSLATIONS["en"].get(key, key))
    if kwargs:
        return template.format(**kwargs)
    return template
