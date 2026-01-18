
from .translations import TRANSLATIONS

def translation_processor(request):
    lang = request.session.get('lang', 'uz')
    
    def translate(key):
        return TRANSLATIONS.get(lang, TRANSLATIONS['uz']).get(key, key)
    
    return {
        't': translate,
        'current_lang': lang
    }
