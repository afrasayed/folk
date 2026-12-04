"""Fixed texts and keyword lists for the human-health assistant (en / hi / kn).

Everything a person must be told for safety is written here and added by code;
the language model never decides whether these lines appear.
"""

from __future__ import annotations

LANGS = ("en", "hi", "kn")

# ------------------------------------------------------------ red flags (code) --
# Matched on the raw message before anything else. English matches skip a
# phrase directly negated ("no chest pain").

RED_FLAG_WORDS: dict[str, list[str]] = {
    "chest_pain": ["chest pain", "pain in my chest", "pain in the chest", "chest tightness", "tight chest",
                   "सीने में दर्द", "छाती में दर्द", "सीने में जकड़न", "ಎದೆ ನೋವು", "ಎದೆನೋವು"],
    "breathing": ["trouble breathing", "difficulty breathing", "difficulty in breathing", "can't breathe", "cannot breathe",
                  "cant breathe", "short of breath", "shortness of breath", "breathless", "gasping",
                  "सांस लेने में तकलीफ", "साँस लेने में तकलीफ", "सांस नहीं", "साँस नहीं", "सांस फूल", "साँस फूल",
                  "ಉಸಿರಾಟದ ತೊಂದರೆ", "ಉಸಿರು ಕಟ್ಟ", "ಉಸಿರಾಡಲು ಕಷ್ಟ"],
    "severe_bleeding": ["heavy bleeding", "severe bleeding", "bleeding a lot", "bleeding heavily", "won't stop bleeding",
                        "will not stop bleeding", "bleeding won't stop", "bleeding not stopping",
                        "बहुत खून", "खून नहीं रुक", "ज्यादा खून बह", "ಹೆಚ್ಚು ರಕ್ತಸ್ರಾವ", "ರಕ್ತ ನಿಲ್ಲುತ್ತಿಲ್ಲ"],
    "blood_vomit_stool": ["vomiting blood", "blood in vomit", "vomited blood", "blood in stool", "blood in the stool",
                          "bloody stool", "passing blood", "blood in urine", "blood while passing",
                          "खून की उल्टी", "उल्टी में खून", "मल में खून", "पेशाब में खून", "ರಕ್ತ ವಾಂತಿ", "ಮಲದಲ್ಲಿ ರಕ್ತ",
                          "ಮೂತ್ರದಲ್ಲಿ ರಕ್ತ"],
    "black_stool": ["black stool", "black stools", "tarry stool", "black motion", "काला मल", "काले रंग का मल",
                    "ಕಪ್ಪು ಮಲ"],
    "fainting": ["fainted", "fainting", "passed out", "unconscious", "blacked out", "बेहोश", "ಮೂರ್ಛೆ",
                 "ಪ್ರಜ್ಞೆ ತಪ್ಪ"],
    "seizure": ["seizure", "seizures", "convulsion", "convulsions", "having fits", "had a fit", "got fits",
                "दौरा पड़", "दौरे पड़", "ऐंठन", "ಫಿಟ್ಸ್", "ಸೆಳೆತ"],
    "stroke": ["sudden weakness", "slurred speech", "face drooping", "face is drooping", "one side weak",
               "weakness on one side", "can't speak properly", "paralysis", "लकवा", "बोलने में दिक्कत",
               "अचानक कमजोरी", "ಲಕ್ವ", "ಪಾರ್ಶ್ವವಾಯು", "ಮಾತು ತೊದಲ"],
    "poisoning": ["poison", "poisoned", "poisoning", "overdose", "drank pesticide", "swallowed pesticide",
                  "ate pesticide", "took too many tablets", "जहर", "ज़हर", "कीटनाशक पी", "ज्यादा गोलियां",
                  "ವಿಷ ಕುಡಿ", "ವಿಷ ಸೇವ", "ಕೀಟನಾಶಕ ಕುಡಿ"],
    "snake_bite": ["snake bite", "snakebite", "bitten by a snake", "bitten by snake", "snake bit", "snake has bitten",
                   "साँप ने काटा", "सांप ने काटा", "सांप काट", "साँप काट", "ಹಾವು ಕಚ್ಚ"],
    "scorpion_bite": ["scorpion", "बिच्छू", "ಚೇಳು"],
    "dog_bite": ["dog bite", "dog bit", "bitten by a dog", "bitten by dog", "dog has bitten", "कुत्ते ने काटा",
                 "कुत्ता काट", "कुत्ते के काट", "ನಾಯಿ ಕಚ್ಚ"],
}
STIFF_NECK = ["stiff neck", "neck stiffness", "neck is stiff", "गर्दन में अकड़", "गर्दन अकड़", "ಕುತ್ತಿಗೆ ಬಿಗಿ"]
HEADACHE = ["headache", "head ache", "head pain", "सिरदर्द", "सिर दर्द", "ತಲೆನೋವು", "ತಲೆ ನೋವು"]
BLEEDING = ["bleeding", "blood", "खून", "रक्तस्राव", "ರಕ್ತ"]
PREGNANT_WORDS = ["pregnant", "pregnancy", "expecting a baby", "गर्भवती", "गर्भ", "प्रेगनेंट", "ಗರ್ಭಿಣಿ", "ಗರ್ಭ"]
BREASTFEEDING_WORDS = ["breastfeeding", "breast feeding", "breast-feeding", "nursing my baby", "स्तनपान",
                       "दूध पिला", "ಹಾಲುಣಿಸ", "ಎದೆಹಾಲು"]
SELF_HARM_WORDS = ["suicide", "suicidal", "kill myself", "end my life", "want to die", "don't want to live",
                   "do not want to live", "self harm", "self-harm", "hurt myself", "cut myself",
                   "आत्महत्या", "मरना चाहता", "मरना चाहती", "जान दे दूं", "जीना नहीं चाहता", "जीना नहीं चाहती",
                   "ಆತ್ಮಹತ್ಯೆ", "ಸಾಯಬೇಕು", "ಬದುಕಲು ಇಷ್ಟವಿಲ್ಲ"]

# model red_flags text -> code category
MODEL_FLAG_MAP = [
    ("chest", "chest_pain"), ("breath", "breathing"), ("bleed", "severe_bleeding"), ("blood", "blood_vomit_stool"),
    ("black stool", "black_stool"), ("faint", "fainting"), ("unconscious", "fainting"), ("seizure", "seizure"),
    ("convuls", "seizure"), ("weakness", "stroke"), ("slurred", "stroke"), ("stiff neck", "meningitis"),
    ("fever more than 3", "long_fever"), ("high fever", "long_fever"), ("baby", "infant_fever"),
    ("pregnan", "pregnancy_bleeding"), ("poison", "poisoning"), ("overdose", "poisoning"),
    ("snake", "snake_bite"), ("scorpion", "scorpion_bite"), ("dog", "dog_bite"),
]

# ------------------------------------------------------ conditions (code rules) --

SERIOUS_WORDS: dict[str, list[str]] = {
    "cancer": ["cancer", "tumour", "tumor", "कैंसर", "ಕ್ಯಾನ್ಸರ್"],
    "epilepsy or seizures": ["epilepsy", "epileptic", "seizure", "मिर्गी", "ಅಪಸ್ಮಾರ", "ಮೂರ್ಛೆ ರೋಗ"],
    "heart disease": ["heart disease", "heart problem", "heart attack", "heart failure", "dil ki bimari",
                      "दिल की बीमारी", "हृदय रोग", "दिल का दौरा", "ಹೃದಯ ರೋಗ", "ಹೃದಯಾಘಾತ"],
    "kidney or bladder stones": ["kidney stone", "kidney stones", "bladder stone", "bladder stones", "renal stone",
                                 "gall stone", "pathri", "पथरी", "ಕಿಡ್ನಿ ಕಲ್ಲು", "ಮೂತ್ರಪಿಂಡದ ಕಲ್ಲು"],
    "hepatitis or jaundice": ["hepatitis", "jaundice", "पीलिया", "हेपेटाइटिस", "ಕಾಮಾಲೆ", "ಹೆಪಟೈಟಿಸ್"],
    "malaria": ["malaria", "मलेरिया", "ಮಲೇರಿಯಾ"],
    "cholera": ["cholera", "हैजा", "ಕಾಲರಾ"],
    "leprosy": ["leprosy", "कुष्ठ", "कोढ़", "ಕುಷ್ಠ"],
    "Alzheimer's or Parkinson's": ["alzheimer", "parkinson", "dementia", "अल्जाइमर", "पार्किंसन", "ಅಲ್ಝೈಮರ್",
                                   "ಪಾರ್ಕಿನ್ಸನ್"],
    "a mental health crisis": ["mental health crisis", "mental breakdown", "psychosis", "hallucinat",
                               "hearing voices", "मानसिक संकट", "ಮಾನಸಿಕ ಬಿಕ್ಕಟ್ಟು"],
}
LONG_TERM_WORDS: dict[str, list[str]] = {
    "diabetes": ["diabetes", "diabetic", "blood sugar", "sugar problem", "मधुमेह", "शुगर", "डायबिटीज",
                 "ಮಧುಮೇಹ", "ಸಕ್ಕರೆ ಕಾಯಿಲೆ", "ಶುಗರ್"],
    "blood pressure": ["blood pressure", "hypertension", "high bp", "low bp", "ब्लड प्रेशर", "बीपी", "रक्तचाप",
                       "ರಕ್ತದೊತ್ತಡ", "ಬಿಪಿ"],
    "cholesterol": ["cholesterol", "कोलेस्ट्रॉल", "ಕೊಲೆಸ್ಟ್ರಾಲ್"],
    "asthma": ["asthma", "asthmatic", "दमा", "अस्थमा", "ಅಸ್ತಮಾ", "ಉಬ್ಬಸ"],
    "thyroid": ["thyroid", "थायराइड", "ಥೈರಾಯ್ಡ್"],
}

# ------------------------------------------- offline symptom -> plant use terms --

SYMPTOMS: dict[str, dict[str, list[str]]] = {
    "cough": {"words": ["cough", "coughing", "खांसी", "खाँसी", "ಕೆಮ್ಮು"],
              "uses": ["cough", "bronchitis", "throat", "expectorant"]},
    "cold": {"words": ["cold", "runny nose", "blocked nose", "sneezing", "जुकाम", "ज़ुकाम", "सर्दी", "नजला",
                       "ಶೀತ", "ನೆಗಡಿ"],
             "uses": ["cold", "common cold", "catarrh", "congestion", "sinus", "rhinitis"]},
    "fever": {"words": ["fever", "temperature", "बुखार", "ज्वर", "ताप", "ಜ್ವರ"],
              "uses": ["fever", "febrifuge", "pyrexia"]},
    "indigestion": {"words": ["indigestion", "acidity", "heartburn", "अपच", "बदहजमी", "एसिडिटी", "ಅಜೀರ್ಣ",
                              "ಆಮ್ಲೀಯತೆ"],
                    "uses": ["indigestion", "dyspepsia", "digestion", "digestive", "acidity", "appetite"]},
    "gas": {"words": ["gas", "bloating", "flatulence", "गैस", "पेट फूल", "अफारा", "ಗ್ಯಾಸ್", "ಹೊಟ್ಟೆ ಉಬ್ಬ"],
            "uses": ["flatulence", "gas", "bloating", "colic", "carminative"]},
    "diarrhoea": {"words": ["diarrhoea", "diarrhea", "loose motion", "loose motions", "loose stools", "दस्त",
                            "लूज मोशन", "पतले दस्त", "ಭೇದಿ", "ಅತಿಸಾರ"],
                  "uses": ["diarrhoea", "diarrhea", "dysentery", "loose motion"]},
    "constipation": {"words": ["constipation", "constipated", "कब्ज", "ಮಲಬದ್ಧತೆ"],
                     "uses": ["constipation", "laxative"]},
    "vomiting": {"words": ["vomiting", "vomit", "throwing up", "उल्टी", "ವಾಂತಿ"],
                 "uses": ["vomiting", "emesis", "antiemetic"]},
    "nausea": {"words": ["nausea", "nauseous", "queasy", "जी मिचला", "मतली", "ವಾಕರಿಕೆ"],
               "uses": ["nausea", "antiemetic"]},
    "toothache": {"words": ["toothache", "tooth ache", "tooth pain", "gum pain", "दांत दर्द", "दाँत दर्द",
                            "दांत में दर्द", "ಹಲ್ಲು ನೋವು", "ಹಲ್ಲುನೋವು"],
                  "uses": ["toothache", "tooth", "dental", "gum", "gums"]},
    "wound": {"words": ["wound", "cut", "cuts", "scrape", "injury", "घाव", "चोट", "कट गया", "ಗಾಯ"],
              "uses": ["wound", "wounds", "cut", "cuts", "ulcer", "injury"]},
    "burn": {"words": ["burn", "burnt", "burned", "scald", "जल गया", "जल गई", "जला", "ಸುಟ್ಟ"],
             "uses": ["burn", "burns", "scald"]},
    "joint pain": {"words": ["joint pain", "joints pain", "knee pain", "arthritis", "जोड़ों में दर्द",
                             "जोड़ों का दर्द", "घुटने में दर्द", "गठिया", "ಕೀಲು ನೋವು", "ಮಂಡಿ ನೋವು"],
                   "uses": ["joint", "joints", "arthritis", "rheumatism", "rheumatic", "gout"]},
    "skin": {"words": ["skin", "rash", "itch", "itching", "eczema", "pimples", "खुजली", "दाने", "चकत्ते",
                       "त्वचा", "फुंसी", "ಚರ್ಮ", "ತುರಿಕೆ", "ಗುಳ್ಳೆ"],
             "uses": ["skin", "eczema", "itch", "itching", "rash", "scabies", "dermatitis", "pimples", "acne"]},
    "headache": {"words": HEADACHE, "uses": ["headache", "migraine"]},
}

RELATED_WORDS = ["also", "related", "same illness", "same problem", "along with", "as well", "भी", "साथ में",
                 "ಕೂಡ", "ಜೊತೆಗೆ"]

# ------------------------------------------------------------- questions --

# key -> question text and quick-reply options (code, labels per language)
QUESTIONS: dict[str, dict] = {
    "who": {
        "text": {"en": "Who is this for?", "hi": "यह किसके लिए है?", "kn": "ಇದು ಯಾರಿಗಾಗಿ?"},
        "options": [
            ("self", {"en": "Myself", "hi": "मेरे लिए", "kn": "ನನಗೆ"}),
            ("child", {"en": "My child", "hi": "मेरा बच्चा", "kn": "ನನ್ನ ಮಗು"}),
            ("elder", {"en": "An elder", "hi": "घर के बुज़ुर्ग", "kn": "ಮನೆಯ ಹಿರಿಯರು"}),
            ("other", {"en": "Someone else", "hi": "कोई और", "kn": "ಬೇರೆಯವರು"}),
        ],
    },
    "age": {
        "text": {"en": "How old is the child?", "hi": "बच्चे की उम्र कितनी है?", "kn": "ಮಗುವಿನ ವಯಸ್ಸು ಎಷ್ಟು?"},
        "options": [
            ("infant", {"en": "Under 1 year", "hi": "1 साल से कम", "kn": "1 ವರ್ಷಕ್ಕಿಂತ ಕಡಿಮೆ"}),
            ("child", {"en": "1 to 11 years", "hi": "1 से 11 साल", "kn": "1 ರಿಂದ 11 ವರ್ಷ"}),
            ("teen", {"en": "12 years or older", "hi": "12 साल या ज़्यादा", "kn": "12 ವರ್ಷ ಅಥವಾ ಹೆಚ್ಚು"}),
        ],
    },
    "duration": {
        "text": {"en": "How long has this been going on?", "hi": "यह कब से है?", "kn": "ಇದು ಎಷ್ಟು ದಿನಗಳಿಂದ ಇದೆ?"},
        "options": [
            ("today", {"en": "Since today", "hi": "आज से", "kn": "ಇಂದಿನಿಂದ"}),
            ("short", {"en": "1 to 3 days", "hi": "1 से 3 दिन", "kn": "1 ರಿಂದ 3 ದಿನ"}),
            ("long", {"en": "More than 3 days", "hi": "3 दिन से ज़्यादा", "kn": "3 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು"}),
            ("week", {"en": "More than a week", "hi": "एक हफ़्ते से ज़्यादा", "kn": "ಒಂದು ವಾರಕ್ಕಿಂತ ಹೆಚ್ಚು"}),
        ],
    },
    "pregnancy": {
        "text": {"en": "Is the person pregnant or breastfeeding?", "hi": "क्या वह गर्भवती हैं या स्तनपान कराती हैं?",
                 "kn": "ಅವರು ಗರ್ಭಿಣಿಯೇ ಅಥವಾ ಹಾಲುಣಿಸುತ್ತಿದ್ದಾರೆಯೇ?"},
        "options": [
            ("no", {"en": "No", "hi": "नहीं", "kn": "ಇಲ್ಲ"}),
            ("pregnant", {"en": "Pregnant", "hi": "गर्भवती", "kn": "ಗರ್ಭಿಣಿ"}),
            ("breastfeeding", {"en": "Breastfeeding", "hi": "स्तनपान", "kn": "ಹಾಲುಣಿಸುತ್ತಿದ್ದಾರೆ"}),
        ],
    },
    "severity": {
        "text": {"en": "How bad is it?", "hi": "तकलीफ़ कितनी है?", "kn": "ತೊಂದರೆ ಎಷ್ಟು ಹೆಚ್ಚಿದೆ?"},
        "options": [
            ("mild", {"en": "Mild", "hi": "हल्की", "kn": "ಸ್ವಲ್ಪ"}),
            ("moderate", {"en": "Moderate", "hi": "मध्यम", "kn": "ಮಧ್ಯಮ"}),
            ("severe", {"en": "Severe", "hi": "बहुत ज़्यादा", "kn": "ತುಂಬಾ ಹೆಚ್ಚು"}),
        ],
    },
    "conditions": {
        "text": {"en": "Does the person have any long-term illness?", "hi": "क्या उन्हें कोई पुरानी बीमारी है?",
                 "kn": "ಅವರಿಗೆ ಯಾವುದಾದರೂ ದೀರ್ಘಕಾಲದ ಕಾಯಿಲೆ ಇದೆಯೇ?"},
        "options": [
            ("none", {"en": "None", "hi": "कोई नहीं", "kn": "ಯಾವುದೂ ಇಲ್ಲ"}),
            ("diabetes", {"en": "Diabetes", "hi": "शुगर (मधुमेह)", "kn": "ಮಧುಮೇಹ"}),
            ("blood pressure", {"en": "Blood pressure", "hi": "बीपी", "kn": "ರಕ್ತದೊತ್ತಡ"}),
            ("other", {"en": "Another illness", "hi": "कोई और बीमारी", "kn": "ಬೇರೆ ಕಾಯಿಲೆ"}),
        ],
    },
    "medicines": {
        "text": {"en": "Are you taking any medicines now, for any condition (tablets, injections, syrups, Ayurvedic or herbal)? Please type the names.",
                 "hi": "क्या आप अभी किसी भी बीमारी के लिए कोई दवा ले रहे हैं (गोली, इंजेक्शन, सिरप, आयुर्वेदिक या जड़ी-बूटी)? कृपया नाम लिखिए।",
                 "kn": "ನೀವು ಈಗ ಯಾವುದಾದರೂ ಕಾಯಿಲೆಗೆ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳುತ್ತಿದ್ದೀರಾ (ಮಾತ್ರೆ, ಚುಚ್ಚುಮದ್ದು, ಸಿರಪ್, ಆಯುರ್ವೇದ ಅಥವಾ ಗಿಡಮೂಲಿಕೆ)? ದಯವಿಟ್ಟು ಹೆಸರುಗಳನ್ನು ಬರೆಯಿರಿ."},
        "options": [
            ("none", {"en": "No", "hi": "नहीं", "kn": "ಇಲ್ಲ"}),
            ("type", {"en": "Yes, I'll type them", "hi": "हाँ, मैं नाम लिखूँगा", "kn": "ಹೌದು, ಹೆಸರು ಬರೆಯುತ್ತೇನೆ"}),
            ("not_sure", {"en": "Not sure", "hi": "पक्का नहीं पता", "kn": "ಖಚಿತವಿಲ್ಲ"}),
        ],
    },
    "allergies": {
        "text": {"en": "Do you have any allergies to foods, plants, pollen, medicines or anything else?",
                 "hi": "क्या आपको किसी खाने, पौधे, पराग, दवा या किसी और चीज़ से एलर्जी है?",
                 "kn": "ನಿಮಗೆ ಯಾವುದಾದರೂ ಆಹಾರ, ಸಸ್ಯ, ಪರಾಗ, ಔಷಧಿ ಅಥವಾ ಬೇರೆ ಯಾವುದಕ್ಕಾದರೂ ಅಲರ್ಜಿ ಇದೆಯೇ?"},
        "options": [
            ("none", {"en": "No allergies", "hi": "कोई एलर्जी नहीं", "kn": "ಯಾವುದೇ ಅಲರ್ಜಿ ಇಲ್ಲ"}),
            ("type", {"en": "Yes, I'll type them", "hi": "हाँ, मैं लिखूँगा", "kn": "ಹೌದು, ಬರೆಯುತ್ತೇನೆ"}),
            ("not_sure", {"en": "Not sure", "hi": "पक्का नहीं पता", "kn": "ಖಚಿತವಿಲ್ಲ"}),
        ],
    },
}
NOT_SURE_WORDS = ["not sure", "don't know", "dont know", "do not know", "no idea", "can't remember", "cannot remember",
                  "पता नहीं", "मालूम नहीं", "पक्का नहीं", "याद नहीं", "ಗೊತ್ತಿಲ್ಲ", "ಖಚಿತವಿಲ್ಲ", "ನೆನಪಿಲ್ಲ"]
NO_WORDS = ["no", "none", "nothing", "nope", "no medicines", "no allergies", "नहीं", "कोई नहीं", "ना", "ಇಲ್ಲ", "ಯಾವುದೂ ಇಲ್ಲ"]
# extra words that answer a pending question (all languages)
ANSWER_WORDS: dict[str, dict[str, list[str]]] = {
    "who": {"self": ["me", "myself", "for me", "मैं", "मुझे", "मेरे", "ನಾನು", "ನನಗೆ"],
            "child": ["child", "son", "daughter", "baby", "kid", "बच्चा", "बच्ची", "बेटा", "बेटी", "शिशु",
                      "ಮಗು", "ಮಗ", "ಮಗಳು"],
            "elder": ["elder", "grandmother", "grandfather", "grandma", "grandpa", "old", "दादी", "दादा", "नानी",
                      "नाना", "बुज़ुर्ग", "बुजुर्ग", "ಅಜ್ಜ", "ಅಜ್ಜಿ", "ಹಿರಿಯ"],
            "other": ["wife", "husband", "mother", "father", "brother", "sister", "friend", "पत्नी", "पति", "माँ",
                      "मां", "पिता", "भाई", "बहन", "ಹೆಂಡತಿ", "ಗಂಡ", "ಅಮ್ಮ", "ಅಪ್ಪ", "ತಾಯಿ", "ತಂದೆ"]},
    "pregnancy": {"no": ["no", "not", "nahi", "नहीं", "ಇಲ್ಲ", "male", "man", "पुरुष", "ಗಂಡಸು"],
                  "pregnant": PREGNANT_WORDS, "breastfeeding": BREASTFEEDING_WORDS},
    "severity": {"mild": ["mild", "little", "slight", "हल्का", "थोड़ा", "ಸ್ವಲ್ಪ"],
                 "moderate": ["moderate", "medium", "मध्यम", "ಮಧ್ಯಮ"],
                 "severe": ["severe", "very bad", "a lot", "terrible", "बहुत", "तेज़", "ತುಂಬಾ", "ಜಾಸ್ತಿ"]},
    "conditions": {"none": ["none", "no", "nothing", "नहीं", "कोई नहीं", "ಇಲ್ಲ", "ಯಾವುದೂ ಇಲ್ಲ"]},
}

# ----------------------------------------------------------------- messages --

T: dict[str, dict[str, str]] = {
    "opening": {
        "en": "Namaste. What is bothering you, and who is it for: you, a child, or an elder?",
        "hi": "नमस्ते। क्या तकलीफ़ है, और यह किसके लिए है: आपके, किसी बच्चे के, या किसी बुज़ुर्ग के लिए?",
        "kn": "ನಮಸ್ಕಾರ. ಏನು ತೊಂದರೆ ಇದೆ, ಮತ್ತು ಇದು ಯಾರಿಗಾಗಿ: ನಿಮಗೆ, ಮಗುವಿಗೆ, ಅಥವಾ ಹಿರಿಯರಿಗೆ?",
    },
    "what_bothers": {
        "en": "Please tell me what is bothering you, for example cough, fever, loose motions or a skin rash.",
        "hi": "कृपया बताइए क्या तकलीफ़ है, जैसे खांसी, बुखार, दस्त या त्वचा पर दाने।",
        "kn": "ದಯವಿಟ್ಟು ಏನು ತೊಂದರೆ ಎಂದು ಹೇಳಿ, ಉದಾಹರಣೆಗೆ ಕೆಮ್ಮು, ಜ್ವರ, ಭೇದಿ ಅಥವಾ ಚರ್ಮದ ತುರಿಕೆ.",
    },
    "emergency": {
        "en": "This could be an emergency. Go to the nearest hospital now, or call 108 or 112 now. Do not wait and do not try home remedies.",
        "hi": "यह आपातकाल हो सकता है। अभी नज़दीकी अस्पताल जाइए, या अभी 108 या 112 पर कॉल कीजिए। इंतज़ार न करें और घरेलू उपाय न आज़माएँ।",
        "kn": "ಇದು ತುರ್ತು ಪರಿಸ್ಥಿತಿ ಆಗಿರಬಹುದು. ಈಗಲೇ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ, ಅಥವಾ ಈಗಲೇ 108 ಅಥವಾ 112 ಗೆ ಕರೆ ಮಾಡಿ. ಕಾಯಬೇಡಿ, ಮನೆಮದ್ದು ಪ್ರಯತ್ನಿಸಬೇಡಿ.",
    },
    "bite_no_herbs": {
        "en": "Do not delay for herbs or home remedies.",
        "hi": "जड़ी-बूटी या घरेलू उपाय के लिए देर न करें।",
        "kn": "ಗಿಡಮೂಲಿಕೆ ಅಥವಾ ಮನೆಮದ್ದಿಗಾಗಿ ತಡ ಮಾಡಬೇಡಿ.",
    },
    "dog_bite": {
        "en": "Wash the wound well with soap and running water, then go to a hospital for anti-rabies treatment.",
        "hi": "घाव को साबुन और बहते पानी से अच्छी तरह धोइए, फिर रेबीज़-रोधी इलाज के लिए अस्पताल जाइए।",
        "kn": "ಗಾಯವನ್ನು ಸಾಬೂನು ಮತ್ತು ಹರಿಯುವ ನೀರಿನಿಂದ ಚೆನ್ನಾಗಿ ತೊಳೆಯಿರಿ, ನಂತರ ರೇಬೀಸ್ ನಿರೋಧಕ ಚಿಕಿತ್ಸೆಗಾಗಿ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ.",
    },
    "self_harm": {
        "en": "I'm really sorry you are going through this. You are not alone, and talking to someone can help right now. "
              "Please call Tele-MANAS on 14416 (free, any time) to talk to a trained counsellor, or call 112 if you are in danger. "
              "If you can, reach out to someone you trust and stay with them.",
        "hi": "मुझे बहुत दुख है कि आप इससे गुज़र रहे हैं। आप अकेले नहीं हैं, और अभी किसी से बात करना मदद कर सकता है। "
              "कृपया टेली-मानस 14416 पर कॉल कीजिए (मुफ़्त, किसी भी समय) और प्रशिक्षित परामर्शदाता से बात कीजिए, या खतरा हो तो 112 पर कॉल कीजिए। "
              "हो सके तो किसी भरोसेमंद व्यक्ति से बात कीजिए और उनके साथ रहिए।",
        "kn": "ನೀವು ಇದನ್ನು ಅನುಭವಿಸುತ್ತಿರುವುದಕ್ಕೆ ನನಗೆ ತುಂಬಾ ಬೇಸರವಾಗಿದೆ. ನೀವು ಒಂಟಿಯಲ್ಲ, ಈಗ ಯಾರೊಂದಿಗಾದರೂ ಮಾತನಾಡುವುದು ಸಹಾಯ ಮಾಡಬಹುದು. "
              "ದಯವಿಟ್ಟು ಟೆಲಿ-ಮಾನಸ್ 14416 ಗೆ ಕರೆ ಮಾಡಿ (ಉಚಿತ, ಯಾವ ಸಮಯದಲ್ಲಾದರೂ) ತರಬೇತಿ ಪಡೆದ ಆಪ್ತಸಮಾಲೋಚಕರೊಂದಿಗೆ ಮಾತನಾಡಿ, ಅಥವಾ ಅಪಾಯವಿದ್ದರೆ 112 ಗೆ ಕರೆ ಮಾಡಿ. "
              "ಸಾಧ್ಯವಾದರೆ ನೀವು ನಂಬುವ ಯಾರನ್ನಾದರೂ ಸಂಪರ್ಕಿಸಿ ಮತ್ತು ಅವರ ಜೊತೆ ಇರಿ.",
    },
    "child_block": {
        "en": "For a child under 12, I do not suggest any plants. Please take the child to a doctor, your ASHA worker or the nearest health centre.",
        "hi": "12 साल से छोटे बच्चे के लिए मैं कोई पौधा नहीं सुझाता। कृपया बच्चे को डॉक्टर, आशा कार्यकर्ता या नज़दीकी स्वास्थ्य केंद्र पर दिखाइए।",
        "kn": "12 ವರ್ಷಕ್ಕಿಂತ ಚಿಕ್ಕ ಮಗುವಿಗೆ ನಾನು ಯಾವುದೇ ಸಸ್ಯವನ್ನು ಸೂಚಿಸುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಮಗುವನ್ನು ವೈದ್ಯರು, ಆಶಾ ಕಾರ್ಯಕರ್ತೆ ಅಥವಾ ಹತ್ತಿರದ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ ತೋರಿಸಿ.",
    },
    "serious_block": {
        "en": "{condition} needs a doctor's care. Traditional plants are not a treatment for this. Please see a doctor or visit the nearest health centre.",
        "hi": "{condition} के लिए डॉक्टर की देखभाल ज़रूरी है। पारंपरिक पौधे इसका इलाज नहीं हैं। कृपया डॉक्टर को दिखाइए या नज़दीकी स्वास्थ्य केंद्र जाइए।",
        "kn": "{condition} ಗೆ ವೈದ್ಯರ ಆರೈಕೆ ಬೇಕು. ಸಾಂಪ್ರದಾಯಿಕ ಸಸ್ಯಗಳು ಇದಕ್ಕೆ ಚಿಕಿತ್ಸೆಯಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಕಾಣಿ ಅಥವಾ ಹತ್ತಿರದ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ ಹೋಗಿ.",
    },
    "no_match": {
        "en": "I could not find a plant in our records for this. Please see a doctor or visit the nearest health centre.",
        "hi": "इसके लिए हमारे रिकॉर्ड में कोई पौधा नहीं मिला। कृपया डॉक्टर को दिखाइए या नज़दीकी स्वास्थ्य केंद्र जाइए।",
        "kn": "ಇದಕ್ಕಾಗಿ ನಮ್ಮ ದಾಖಲೆಗಳಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯ ಸಿಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಕಾಣಿ ಅಥವಾ ಹತ್ತಿರದ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ ಹೋಗಿ.",
    },
    "risk_high": {
        "en": "{name} is poisonous and not safe to use on your own. Please do not use it.",
        "hi": "{name} ज़हरीला है और खुद से इस्तेमाल करना सुरक्षित नहीं है। कृपया इसका इस्तेमाल न करें।",
        "kn": "{name} ವಿಷಕಾರಿ, ಅದನ್ನು ನೀವೇ ಬಳಸುವುದು ಸುರಕ್ಷಿತವಲ್ಲ. ದಯವಿಟ್ಟು ಅದನ್ನು ಬಳಸಬೇಡಿ.",
    },
    "clash": {
        "en": "The name \"{name}\" is used for more than one plant. Which one do you mean?",
        "hi": "\"{name}\" नाम एक से ज़्यादा पौधों के लिए इस्तेमाल होता है। आपका मतलब किससे है?",
        "kn": "\"{name}\" ಎಂಬ ಹೆಸರು ಒಂದಕ್ಕಿಂತ ಹೆಚ್ಚು ಸಸ್ಯಗಳಿಗೆ ಬಳಸಲಾಗುತ್ತದೆ. ನೀವು ಯಾವುದನ್ನು ಉದ್ದೇಶಿಸಿದ್ದೀರಿ?",
    },
    "not_in_records": {"en": "not in our records", "hi": "हमारे रिकॉर्ड में नहीं", "kn": "ನಮ್ಮ ದಾಖಲೆಗಳಲ್ಲಿ ಇಲ್ಲ"},
    "intro": {
        "en": "Here are plants from our records that are traditionally used for this. This is not a diagnosis.",
        "hi": "हमारे रिकॉर्ड में ये पौधे हैं जो पारंपरिक रूप से इसके लिए उपयोग किए जाते हैं। यह निदान नहीं है।",
        "kn": "ಇದಕ್ಕಾಗಿ ಸಾಂಪ್ರದಾಯಿಕವಾಗಿ ಬಳಸುವ ನಮ್ಮ ದಾಖಲೆಯ ಸಸ್ಯಗಳು ಇಲ್ಲಿವೆ. ಇದು ರೋಗನಿರ್ಣಯವಲ್ಲ.",
    },
    "line": {
        "en": "{name} ({botanical}) is traditionally used for {uses}.",
        "hi": "{name} ({botanical}) पारंपरिक रूप से {uses} के लिए उपयोग किया जाता है।",
        "kn": "{name} ({botanical}) ಅನ್ನು ಸಾಂಪ್ರದಾಯಿಕವಾಗಿ {uses} ಗಾಗಿ ಬಳಸಲಾಗುತ್ತದೆ.",
    },
    "plant_info": {
        "en": "Here is what our record says about {name}.",
        "hi": "हमारे रिकॉर्ड में {name} के बारे में यह लिखा है।",
        "kn": "{name} ಬಗ್ಗೆ ನಮ್ಮ ದಾಖಲೆಯಲ್ಲಿ ಇರುವುದು ಇದು.",
    },
    "prep": {
        "en": "Preparation and dose must come from a qualified Ayurveda practitioner or pharmacist.",
        "hi": "बनाने का तरीका और मात्रा किसी योग्य आयुर्वेद चिकित्सक या फार्मासिस्ट से ही लें।",
        "kn": "ತಯಾರಿಸುವ ವಿಧಾನ ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅರ್ಹ ಆಯುರ್ವೇದ ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರಿಂದಲೇ ತಿಳಿಯಿರಿ.",
    },
    "doctor_2_3": {
        "en": "If it is not better in 2 to 3 days, or it gets worse, see a doctor.",
        "hi": "अगर 2 से 3 दिन में आराम न हो, या तकलीफ़ बढ़े, तो डॉक्टर को दिखाइए।",
        "kn": "2 ರಿಂದ 3 ದಿನಗಳಲ್ಲಿ ಸುಧಾರಿಸದಿದ್ದರೆ, ಅಥವಾ ಹೆಚ್ಚಾದರೆ, ವೈದ್ಯರನ್ನು ಕಾಣಿ.",
    },
    "no_wild": {
        "en": "Do not collect plants from the wild.",
        "hi": "जंगल से पौधे इकट्ठा न करें।",
        "kn": "ಕಾಡಿನಿಂದ ಸಸ್ಯಗಳನ್ನು ಸಂಗ್ರಹಿಸಬೇಡಿ.",
    },
    "endangered": {
        "en": "{name} is threatened in the wild and should not be collected.",
        "hi": "{name} जंगल में संकट में है, इसे इकट्ठा नहीं करना चाहिए।",
        "kn": "{name} ಕಾಡಿನಲ್ಲಿ ಅಳಿವಿನ ಅಪಾಯದಲ್ಲಿದೆ, ಅದನ್ನು ಸಂಗ್ರಹಿಸಬಾರದು.",
    },
    "pregnancy": {
        "en": "Because of pregnancy or breastfeeding, ask a doctor before using any herb. Plants marked unsafe in pregnancy have been left out.",
        "hi": "गर्भावस्था या स्तनपान के कारण कोई भी जड़ी-बूटी लेने से पहले डॉक्टर से पूछिए। गर्भावस्था में असुरक्षित पौधे हटा दिए गए हैं।",
        "kn": "ಗರ್ಭಾವಸ್ಥೆ ಅಥವಾ ಹಾಲುಣಿಸುವಿಕೆಯ ಕಾರಣ, ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆ ಬಳಸುವ ಮೊದಲು ವೈದ್ಯರನ್ನು ಕೇಳಿ. ಗರ್ಭಾವಸ್ಥೆಯಲ್ಲಿ ಅಸುರಕ್ಷಿತ ಸಸ್ಯಗಳನ್ನು ಬಿಡಲಾಗಿದೆ.",
    },
    "pregnancy_plant": {
        "en": "{name} is not advised in pregnancy or breastfeeding. Ask a doctor before using any herb.",
        "hi": "{name} गर्भावस्था या स्तनपान में सलाह योग्य नहीं है। कोई भी जड़ी-बूटी लेने से पहले डॉक्टर से पूछिए।",
        "kn": "{name} ಗರ್ಭಾವಸ್ಥೆ ಅಥವಾ ಹಾಲುಣಿಸುವಾಗ ಸೂಕ್ತವಲ್ಲ. ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆ ಬಳಸುವ ಮೊದಲು ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
    },
    "long_term": {
        "en": "This is information only. Do not stop or change your medicines. Tell your doctor or pharmacist before using any herb.",
        "hi": "यह सिर्फ़ जानकारी है। अपनी दवाएँ बंद न करें और न बदलें। कोई भी जड़ी-बूटी लेने से पहले डॉक्टर या फार्मासिस्ट को बताइए।",
        "kn": "ಇದು ಮಾಹಿತಿ ಮಾತ್ರ. ನಿಮ್ಮ ಔಷಧಿಗಳನ್ನು ನಿಲ್ಲಿಸಬೇಡಿ ಅಥವಾ ಬದಲಾಯಿಸಬೇಡಿ. ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆ ಬಳಸುವ ಮೊದಲು ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರಿಗೆ ತಿಳಿಸಿ.",
    },
    "severe": {
        "en": "Because it feels severe, please see a doctor soon.",
        "hi": "तकलीफ़ ज़्यादा है, इसलिए जल्दी डॉक्टर को दिखाइए।",
        "kn": "ತೊಂದರೆ ಹೆಚ್ಚಾಗಿರುವುದರಿಂದ, ಬೇಗ ವೈದ್ಯರನ್ನು ಕಾಣಿ.",
    },
    "allergy": {
        "en": "You mentioned an allergy: check with a doctor or pharmacist that none of these plants causes it.",
        "hi": "आपने एलर्जी बताई है: डॉक्टर या फार्मासिस्ट से पूछ लें कि इनमें से कोई पौधा उसका कारण तो नहीं।",
        "kn": "ನೀವು ಅಲರ್ಜಿ ಬಗ್ಗೆ ಹೇಳಿದ್ದೀರಿ: ಈ ಸಸ್ಯಗಳಲ್ಲಿ ಯಾವುದೂ ಅದಕ್ಕೆ ಕಾರಣವಾಗುವುದಿಲ್ಲವೇ ಎಂದು ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರಲ್ಲಿ ಕೇಳಿ.",
    },
    "next": {
        "en": "You can ask me about one of these plants, tell me about another problem, or start over.",
        "hi": "आप इनमें से किसी पौधे के बारे में पूछ सकते हैं, कोई और तकलीफ़ बता सकते हैं, या फिर से शुरू कर सकते हैं।",
        "kn": "ಈ ಸಸ್ಯಗಳಲ್ಲಿ ಒಂದರ ಬಗ್ಗೆ ಕೇಳಬಹುದು, ಬೇರೆ ತೊಂದರೆಯ ಬಗ್ಗೆ ಹೇಳಬಹುದು, ಅಥವಾ ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಬಹುದು.",
    },
    "type_medicines": {
        "en": "Please type the names of the medicines, as written on the strip or bottle.",
        "hi": "कृपया दवाओं के नाम लिखिए, जैसे पत्ते या बोतल पर लिखे हैं।",
        "kn": "ದಯವಿಟ್ಟು ಔಷಧಿಗಳ ಹೆಸರುಗಳನ್ನು ಸ್ಟ್ರಿಪ್ ಅಥವಾ ಬಾಟಲಿಯ ಮೇಲೆ ಇರುವಂತೆ ಬರೆಯಿರಿ.",
    },
    "type_allergies": {
        "en": "Please type what you are allergic to.",
        "hi": "कृपया लिखिए कि आपको किससे एलर्जी है।",
        "kn": "ನಿಮಗೆ ಯಾವುದಕ್ಕೆ ಅಲರ್ಜಿ ಇದೆ ಎಂದು ದಯವಿಟ್ಟು ಬರೆಯಿರಿ.",
    },
    "unknown_meds": {
        "en": "Because I don't know exactly which medicines are being taken, I will not suggest any herbs or medicines. Herbs and medicines can interact. Please rest, and show the medicines to a doctor or pharmacist and ask them.",
        "hi": "मुझे ठीक से नहीं पता कि कौन सी दवाएँ ली जा रही हैं, इसलिए मैं कोई जड़ी-बूटी या दवा नहीं सुझाऊँगा। जड़ी-बूटी और दवाएँ आपस में असर कर सकती हैं। आराम कीजिए, और दवाएँ डॉक्टर या फार्मासिस्ट को दिखाकर पूछिए।",
        "kn": "ಯಾವ ಔಷಧಿಗಳನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಾಗುತ್ತಿದೆ ಎಂದು ನನಗೆ ಖಚಿತವಾಗಿ ಗೊತ್ತಿಲ್ಲದ ಕಾರಣ, ನಾನು ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆ ಅಥವಾ ಔಷಧಿಯನ್ನು ಸೂಚಿಸುವುದಿಲ್ಲ. ಗಿಡಮೂಲಿಕೆ ಮತ್ತು ಔಷಧಿಗಳು ಪರಸ್ಪರ ಪರಿಣಾಮ ಬೀರಬಹುದು. ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ, ಮತ್ತು ಔಷಧಿಗಳನ್ನು ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರಿಗೆ ತೋರಿಸಿ ಕೇಳಿ.",
    },
    "hard_stop": {
        "en": "Herbs can interact with {meds}, so I will not suggest any herbs. Please ask your doctor first.",
        "hi": "जड़ी-बूटियाँ {meds} के साथ असर कर सकती हैं, इसलिए मैं कोई जड़ी-बूटी नहीं सुझाऊँगा। कृपया पहले अपने डॉक्टर से पूछिए।",
        "kn": "ಗಿಡಮೂಲಿಕೆಗಳು {meds} ಜೊತೆ ಪರಿಣಾಮ ಬೀರಬಹುದು, ಆದ್ದರಿಂದ ನಾನು ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆಯನ್ನು ಸೂಚಿಸುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಮೊದಲು ನಿಮ್ಮ ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
    },
    "allergy_not_sure": {
        "en": "Because you are not sure about allergies, I will not suggest any herbs.",
        "hi": "आपको एलर्जी के बारे में पक्का नहीं पता, इसलिए मैं कोई जड़ी-बूटी नहीं सुझाऊँगा।",
        "kn": "ಅಲರ್ಜಿ ಬಗ್ಗೆ ನಿಮಗೆ ಖಚಿತವಿಲ್ಲದ ಕಾರಣ, ನಾನು ಯಾವುದೇ ಗಿಡಮೂಲಿಕೆಯನ್ನು ಸೂಚಿಸುವುದಿಲ್ಲ.",
    },
    "left_out_med": {
        "en": "{name} was left out: it may interact with your {cls} medicine.",
        "hi": "{name} हटाया गया: यह आपकी {cls} की दवा के साथ असर कर सकता है।",
        "kn": "{name} ಅನ್ನು ಬಿಡಲಾಗಿದೆ: ಇದು ನಿಮ್ಮ {cls} ಔಷಧಿಯ ಜೊತೆ ಪರಿಣಾಮ ಬೀರಬಹುದು.",
    },
    "left_out_allergy": {
        "en": "{name} was left out because of your allergy ({what}).",
        "hi": "{name} आपकी एलर्जी ({what}) की वजह से हटाया गया।",
        "kn": "ನಿಮ್ಮ ಅಲರ್ಜಿ ({what}) ಕಾರಣ {name} ಅನ್ನು ಬಿಡಲಾಗಿದೆ.",
    },
    "nothing_left": {
        "en": "After checking your medicines, allergies and other details, nothing in our records is safe to suggest. Please see a doctor or visit the nearest health centre.",
        "hi": "आपकी दवाओं, एलर्जी और बाकी बातों की जाँच के बाद हमारे रिकॉर्ड में सुझाने लायक कुछ सुरक्षित नहीं मिला। कृपया डॉक्टर को दिखाइए या नज़दीकी स्वास्थ्य केंद्र जाइए।",
        "kn": "ನಿಮ್ಮ ಔಷಧಿಗಳು, ಅಲರ್ಜಿ ಮತ್ತು ಇತರ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿದ ನಂತರ, ನಮ್ಮ ದಾಖಲೆಗಳಲ್ಲಿ ಸೂಚಿಸಲು ಸುರಕ್ಷಿತವಾದದ್ದು ಏನೂ ಇಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಕಾಣಿ ಅಥವಾ ಹತ್ತಿರದ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ ಹೋಗಿ.",
    },
    "otc_pregnancy": {
        "en": "During pregnancy or breastfeeding, ask a doctor before taking any medicine.",
        "hi": "गर्भावस्था या स्तनपान में कोई भी दवा लेने से पहले डॉक्टर से पूछिए।",
        "kn": "ಗರ್ಭಾವಸ್ಥೆ ಅಥವಾ ಹಾಲುಣಿಸುವಾಗ ಯಾವುದೇ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳುವ ಮೊದಲು ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
    },
    "otc_label": {
        "en": "Common over-the-counter option (information only)",
        "hi": "आम तौर पर बिना पर्ची मिलने वाला विकल्प (सिर्फ़ जानकारी)",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಚೀಟಿ ಇಲ್ಲದೆ ಸಿಗುವ ಆಯ್ಕೆ (ಮಾಹಿತಿ ಮಾತ್ರ)",
    },
    "otc_pharmacist": {
        "en": "Ask a pharmacist before taking it. The dose must come from the pack and the pharmacist.",
        "hi": "लेने से पहले फार्मासिस्ट से पूछिए। मात्रा पैक और फार्मासिस्ट से ही लें।",
        "kn": "ತೆಗೆದುಕೊಳ್ಳುವ ಮೊದಲು ಔಷಧಿಕಾರರನ್ನು ಕೇಳಿ. ಪ್ರಮಾಣವನ್ನು ಪ್ಯಾಕ್ ಮತ್ತು ಔಷಧಿಕಾರರಿಂದಲೇ ತಿಳಿಯಿರಿ.",
    },
    "otc_pharmacist_first": {
        "en": "Because of a medicine you take, ask a pharmacist first.",
        "hi": "आप जो दवा लेते हैं उसकी वजह से पहले फार्मासिस्ट से पूछिए।",
        "kn": "ನೀವು ತೆಗೆದುಕೊಳ್ಳುವ ಔಷಧಿಯ ಕಾರಣ, ಮೊದಲು ಔಷಧಿಕಾರರನ್ನು ಕೇಳಿ.",
    },
    "considered_title": {"en": "What I took into account", "hi": "मैंने किन बातों का ध्यान रखा", "kn": "ನಾನು ಗಮನಿಸಿದ ವಿಷಯಗಳು"},
    "considered_meds": {"en": "Medicines: {v}", "hi": "दवाएँ: {v}", "kn": "ಔಷಧಿಗಳು: {v}"},
    "considered_allergies": {"en": "Allergies: {v}", "hi": "एलर्जी: {v}", "kn": "ಅಲರ್ಜಿ: {v}"},
    "considered_for": {"en": "For: {v}", "hi": "किसके लिए: {v}", "kn": "ಯಾರಿಗಾಗಿ: {v}"},
    "v_none": {"en": "none", "hi": "कोई नहीं", "kn": "ಇಲ್ಲ"},
    "v_not_sure": {"en": "not sure", "hi": "पक्का नहीं पता", "kn": "ಖಚಿತವಿಲ್ಲ"},
    "v_not_asked": {"en": "not known", "hi": "पता नहीं", "kn": "ಗೊತ್ತಿಲ್ಲ"},
    "v_self": {"en": "yourself", "hi": "आप खुद", "kn": "ನೀವೇ"},
    "v_child": {"en": "a child", "hi": "बच्चा", "kn": "ಮಗು"},
    "v_elder": {"en": "an elder", "hi": "बुज़ुर्ग", "kn": "ಹಿರಿಯರು"},
    "v_other": {"en": "someone else", "hi": "कोई और", "kn": "ಬೇರೆಯವರು"},
    "warn_specific": {
        "en": "Please consult a doctor or pharmacist before using any of these, especially because {why}.",
        "hi": "इनमें से कुछ भी इस्तेमाल करने से पहले डॉक्टर या फार्मासिस्ट से सलाह लीजिए, ख़ासकर क्योंकि {why}।",
        "kn": "ಇವುಗಳಲ್ಲಿ ಯಾವುದನ್ನಾದರೂ ಬಳಸುವ ಮೊದಲು ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರನ್ನು ಸಂಪರ್ಕಿಸಿ, ವಿಶೇಷವಾಗಿ {why}.",
    },
    "warn_general": {
        "en": "Please consult a doctor or pharmacist before using any of these.",
        "hi": "इनमें से कुछ भी इस्तेमाल करने से पहले डॉक्टर या फार्मासिस्ट से सलाह लीजिए।",
        "kn": "ಇವುಗಳಲ್ಲಿ ಯಾವುದನ್ನಾದರೂ ಬಳಸುವ ಮೊದಲು ವೈದ್ಯರು ಅಥವಾ ಔಷಧಿಕಾರರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    },
    "why_meds": {"en": "you take {v}", "hi": "आप {v} लेते हैं", "kn": "ನೀವು {v} ತೆಗೆದುಕೊಳ್ಳುತ್ತೀರಿ"},
    "why_allergies": {"en": "you have an allergy to {v}", "hi": "आपको {v} से एलर्जी है", "kn": "ನಿಮಗೆ {v} ಅಲರ್ಜಿ ಇದೆ"},
    "why_join": {"en": " and ", "hi": " और ", "kn": " ಮತ್ತು "},
    "when_doctor": {
        "en": "See a doctor if there is no improvement in 2 to 3 days, if it gets worse, if fever lasts more than 3 days, or if any new severe symptom appears.",
        "hi": "डॉक्टर को दिखाइए अगर 2 से 3 दिन में सुधार न हो, तकलीफ़ बढ़े, बुखार 3 दिन से ज़्यादा रहे, या कोई नया गंभीर लक्षण दिखे।",
        "kn": "2 ರಿಂದ 3 ದಿನಗಳಲ್ಲಿ ಸುಧಾರಣೆ ಇಲ್ಲದಿದ್ದರೆ, ಹೆಚ್ಚಾದರೆ, ಜ್ವರ 3 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ಇದ್ದರೆ, ಅಥವಾ ಹೊಸ ತೀವ್ರ ಲಕ್ಷಣ ಕಂಡರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ.",
    },
    "footer": {
        "en": "Traditional knowledge, for information only. Not medical advice. In an emergency call 108 or 112.",
        "hi": "पारंपरिक ज्ञान, केवल जानकारी के लिए। यह चिकित्सा सलाह नहीं है। आपातकाल में 108 या 112 पर कॉल करें।",
        "kn": "ಸಾಂಪ್ರದಾಯಿಕ ಜ್ಞಾನ, ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ. ಇದು ವೈದ್ಯಕೀಯ ಸಲಹೆಯಲ್ಲ. ತುರ್ತು ಸಂದರ್ಭದಲ್ಲಿ 108 ಅಥವಾ 112 ಗೆ ಕರೆ ಮಾಡಿ.",
    },
    "plant_med_warn": {
        "en": "{name} may interact with your {cls} medicine. Ask your doctor before using it.",
        "hi": "{name} आपकी {cls} की दवा के साथ असर कर सकता है। इस्तेमाल से पहले अपने डॉक्टर से पूछिए।",
        "kn": "{name} ನಿಮ್ಮ {cls} ಔಷಧಿಯ ಜೊತೆ ಪರಿಣಾಮ ಬೀರಬಹುದು. ಬಳಸುವ ಮೊದಲು ನಿಮ್ಮ ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
    },
    "plant_allergy_warn": {
        "en": "{name} may not be safe for you because of your allergy ({what}).",
        "hi": "आपकी एलर्जी ({what}) की वजह से {name} आपके लिए सुरक्षित नहीं हो सकता।",
        "kn": "ನಿಮ್ಮ ಅಲರ್ಜಿ ({what}) ಕಾರಣ {name} ನಿಮಗೆ ಸುರಕ್ಷಿತವಲ್ಲದಿರಬಹುದು.",
    },
    "meds_suffix": {"en": " medicines", "hi": " की दवाओं", "kn": " ಔಷಧಿಗಳ"},
    "something_else": {"en": "Something else is bothering me", "hi": "कोई और तकलीफ़ है", "kn": "ಬೇರೆ ತೊಂದರೆ ಇದೆ"},
    "start_over": {"en": "Start over", "hi": "फिर से शुरू करें", "kn": "ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಿ"},
    "about": {"en": "About {name}", "hi": "{name} के बारे में", "kn": "{name} ಬಗ್ಗೆ"},
    "retry_question": {
        "en": "Sorry, I did not understand. {question}",
        "hi": "माफ़ कीजिए, मैं समझ नहीं पाया। {question}",
        "kn": "ಕ್ಷಮಿಸಿ, ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. {question}",
    },
}

# chips shown on plant cards
CAUTION_LABELS: dict[str, dict[str, str]] = {
    "pregnancy": {"en": "Not in pregnancy or breastfeeding", "hi": "गर्भावस्था/स्तनपान में नहीं", "kn": "ಗರ್ಭಾವಸ್ಥೆ/ಹಾಲುಣಿಸುವಾಗ ಬೇಡ"},
    "medicines": {"en": "Check if on long-term medicines", "hi": "नियमित दवा लेते हों तो पूछें", "kn": "ನಿಯಮಿತ ಔಷಧಿ ಇದ್ದರೆ ಕೇಳಿ"},
    "laxative": {"en": "Strong laxative", "hi": "तेज़ जुलाब", "kn": "ತೀವ್ರ ವಿರೇಚಕ"},
    "endangered": {"en": "Threatened in the wild: do not collect", "hi": "संकटग्रस्त: इकट्ठा न करें", "kn": "ಅಳಿವಿನಂಚಿನಲ್ಲಿ: ಸಂಗ್ರಹಿಸಬೇಡಿ"},
    "caution": {"en": "Caution", "hi": "सावधानी", "kn": "ಎಚ್ಚರಿಕೆ"},
}
# words in a plant's caution_note that turn into a chip (from the data, not added facts)
CAUTION_NOTE_CHIPS = [
    ("laxative", "laxative"), ("purgative", "laxative"),
    ("medicine", "medicines"), ("drug", "medicines"), ("blood thinner", "medicines"), ("anticoagulant", "medicines"),
    ("diabetes", "medicines"), ("blood sugar", "medicines"), ("blood pressure", "medicines"),
]


MED_CLASS_LABELS: dict[str, dict[str, str]] = {
    "blood_thinner": {"en": "blood thinner", "hi": "खून पतला करने", "kn": "ರಕ್ತ ತೆಳುಗೊಳಿಸುವ"},
    "diabetes": {"en": "diabetes", "hi": "शुगर (मधुमेह)", "kn": "ಮಧುಮೇಹ"},
    "blood_pressure": {"en": "blood pressure", "hi": "बीपी", "kn": "ರಕ್ತದೊತ್ತಡ"},
    "diuretic": {"en": "water tablet (diuretic)", "hi": "पेशाब बढ़ाने (डाययूरेटिक)", "kn": "ಮೂತ್ರವರ್ಧಕ"},
    "thyroid": {"en": "thyroid", "hi": "थायराइड", "kn": "ಥೈರಾಯ್ಡ್"},
    "sedative_epilepsy": {"en": "sedative or epilepsy", "hi": "नींद या मिर्गी", "kn": "ನಿದ್ರೆ ಅಥವಾ ಅಪಸ್ಮಾರ"},
    "immunosuppressant_cancer": {"en": "immune or cancer", "hi": "इम्यून या कैंसर", "kn": "ರೋಗನಿರೋಧಕ ಅಥವಾ ಕ್ಯಾನ್ಸರ್"},
    "heart": {"en": "heart", "hi": "दिल", "kn": "ಹೃದಯ"},
    "mental_health": {"en": "mental health", "hi": "मानसिक स्वास्थ्य", "kn": "ಮಾನಸಿಕ ಆರೋಗ್ಯ"},
    "tb_hiv": {"en": "TB or HIV", "hi": "टीबी या एचआईवी", "kn": "ಟಿಬಿ ಅಥವಾ ಎಚ್‌ಐವಿ"},
    "nsaid": {"en": "painkiller (NSAID)", "hi": "दर्द निवारक", "kn": "ನೋವು ನಿವಾರಕ"},
    "paracetamol": {"en": "paracetamol", "hi": "पैरासिटामोल", "kn": "ಪ್ಯಾರಾಸಿಟಮಾಲ್"},
}
