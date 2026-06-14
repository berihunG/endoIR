
LANGUAGE_CODES = {
    "Amharic": "am",
    "Tigrigna": "ti",
    "Afaan Oromo": "om",
    "Soomaaligna": "so",
    "Afar": "aa",
    "Guragegna": "am",
    "Wolaytgna": "am",
}

FALLBACK = {
    "ጤና": {"Tigrigna": "ጥዕና", "Afaan Oromo": "fayyaa", "Soomaaligna": "caafimaad", "Afar": "qaafiyat", "Guragegna": "ጤና", "Wolaytgna": "payyatetta"},
    "ትምህርት": {"Tigrigna": "ትምህርቲ", "Afaan Oromo": "barnoota", "Soomaaligna": "waxbarasho", "Afar": "baritto", "Guragegna": "ትምህርት", "Wolaytgna": "timirte"},
    "ቡና": {"Tigrigna": "ቡን", "Afaan Oromo": "buna", "Soomaaligna": "bun", "Afar": "buna", "Guragegna": "ቡና", "Wolaytgna": "tukkiya"},
    "አፋር": {"Afar": "Qafar", "Afaan Oromo": "Afar", "Soomaaligna": "Afar", "Tigrigna": "ኣፋር", "Guragegna": "አፋር", "Wolaytgna": "Afar"},
    "መድኃኒታችን": {"Tigrigna": "መድሓኒና", "Afaan Oromo": "Fayyisaa keenya", "Soomaaligna": "Badbaadiyaheenna", "Afar": "nagoysa", "Guragegna": "መድኃኒታችን", "Wolaytgna": "Ashshiyaagaa"},
    "እግዚአብሔር": {"Tigrigna": "እግዚኣብሄር", "Afaan Oromo": "Waaqa", "Soomaaligna": "Ilaah", "Afar": "Yalli", "Guragegna": "እግዚአብሔር", "Wolaytgna": "Xoossa"},
}

def fallback_translate(query, target_lang):
    output = []
    for token in query.split():
        clean = token.strip("።፣፤፥,.!?;:")
        output.append(FALLBACK.get(clean, {}).get(target_lang, clean))
    return " ".join(output)

def online_translate(query, source_lang, target_lang):
    try:
        from deep_translator import GoogleTranslator
        source_code = "auto" if source_lang == "Auto/Unknown" else LANGUAGE_CODES.get(source_lang, "auto")
        target_code = LANGUAGE_CODES.get(target_lang)
        if not target_code:
            return fallback_translate(query, target_lang)
        return GoogleTranslator(source=source_code, target=target_code).translate(query)
    except Exception:
        return fallback_translate(query, target_lang)

def translate_query(query, source_lang, target_langs):
    return {lang: (query if lang == source_lang else online_translate(query, source_lang, lang)) for lang in target_langs}

def expand_query_simple(original_query, translations):
    return " ".join([original_query] + [v for v in translations.values() if v])
