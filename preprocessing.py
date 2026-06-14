
import re
import string

ETHIOPIC_PUNCTUATION = "።፣፤፥፦፧፨"

STOPWORDS = {
    "Amharic": {"እና", "ወደ", "ነው", "ናቸው", "ይህ", "ያ", "እንደ", "ላይ", "ስለ"},
    "Tigrigna": {"እና", "ናብ", "እዩ", "እያ", "እዮም", "እዚ", "እቲ"},
    "Afaan Oromo": {"fi", "kan", "inni", "isheen", "kun", "sun", "keessa"},
    "Guragegna": {"እና", "ወደ", "ነው", "ይህ"},
    "Wolaytgna": {"nne", "giddo", "he", "ha", "issi"},
    "Soomaaligna": {"iyo", "waa", "ka", "ku", "la", "in", "si"},
    "Afar": {"kee", "ka", "ta", "iti", "is", "anu", "atu", "innih", "wonna"},
}

CONTEXT_EXPANSION = {
    "coffee": ["buna", "ቡና", "culture", "export", "ethiopia"],
    "ቡና": ["coffee", "buna", "culture", "export", "ኢትዮጵያ"],
    "health": ["ጤና", "fayyaa", "caafimaad", "qaafiyat", "ጥዕና"],
    "ጤና": ["health", "fayyaa", "caafimaad", "qaafiyat", "ጥዕና"],
    "education": ["ትምህርት", "barnoota", "waxbarasho", "baritto"],
    "ትምህርት": ["education", "barnoota", "waxbarasho", "baritto"],
    "afar": ["qafar", "afaraf", "afar language", "indigenous language"],
    "qafar": ["afar", "afaraf", "afar language"],
    "qaafiyat": ["health", "ጤና", "fayyaa", "caafimaad"],
    "baritto": ["education", "ትምህርት", "barnoota", "waxbarasho"],
}

def normalize_text(text):
    text = str(text).replace("\u200c", " ").replace("\u200d", " ")
    return re.sub(r"\s+", " ", text).strip()

def remove_punctuation(text):
    punct = ETHIOPIC_PUNCTUATION + string.punctuation
    return text.translate(str.maketrans({ch: " " for ch in punct}))

def tokenize(text):
    return [t for t in remove_punctuation(normalize_text(text)).lower().split() if t.strip()]

def expand_context_tokens(tokens):
    expanded = list(tokens)
    for token in tokens:
        expanded.extend(CONTEXT_EXPANSION.get(token, []))
    return expanded

def preprocess_text(text, language=None, expand_context=False):
    tokens = tokenize(text)
    if language in STOPWORDS:
        tokens = [t for t in tokens if t not in STOPWORDS[language]]
    if expand_context:
        tokens = expand_context_tokens(tokens)
    return tokens
