"""JUST ONE SMALL FEE: record every spoken line for Ep1-5 with ElevenLabs (key injected by the session proxy).
Cast (names changed from the real case): Nidhin = Dev Shah, Amma = Samitha, Sanju = Will, SI Reshma = Amara,
FASTRIX "Rahul" = Farook, "Manoj" = Adam, "Sameer" = Karthik, tech-park reception = Thendral, phone operator = Sunaina.
Writes specials/fee/epNN/audio/<id>.mp3 and lines.json. Skips lines already recorded. Usage: python3 record_voices.py [ep ...]"""
import os, sys, json
sys.path.insert(0, '/home/user/Countdown-/horror-series/season2/audio/tools')
import el

V = {'nidhin': '0GX60Gc0c2xLTa6QCDkV', 'amma': 'OPggdAvz9vtogYnK5Ge4', 'sanju': 'bIHbv24MWmeRgasZH58o',
     'reshma': '896Jb7AxcYyesi7deFZe', 'rahul': 'SwnikhyTiSvP1pbTn2JZ', 'manoj': 'pNInz6obpgDQGcFmaJgB',
     'sameer': 'fWV01zF465JcQcwuvCln', 'reception': 'ZlBDYHEGOiRFvRY6BAQW', 'operator': 'yKFTEjTq0Guej6BYRDOV'}
ML, EN = 'ml', 'en'
LINES = {
    1: [('n1', 'nidhin', ML, 'അതായിരുന്നു ആദ്യത്തെ രണ്ടായിരം.'),
        ('n2', 'nidhin', ML, 'വീട്ടിൽ ഒരു ലോൺ ഉണ്ടായിരുന്നു. അമ്മയുടെ മാല പണയത്തിൽ.'),
        ('n3', 'nidhin', ML, 'ബാങ്ക് പറഞ്ഞു: പറ്റില്ല.'),
        ('n4', 'nidhin', ML, 'അപ്പോഴാണ് ആ ആഡ് കണ്ടത്.'),
        ('r1', 'rahul', EN, '[warm] Hello sir, Rahul from Fastrix Finance. Your profile is eligible. Very easy process.'),
        ('n5', 'nidhin', ML, 'സീലും ഒപ്പും ഒക്കെ ഉണ്ട്… ശരിക്കുള്ളതാ.'),
        ('r2', 'rahul', EN, 'Only processing fee, two thousand rupees, sir. Refundable. Loan will be in your account in twenty-four hours.'),
        ('r3', 'rahul', EN, '[serious] Sir… one small problem.')],
    2: [('m1', 'manoj', EN, 'Your account number mismatch, sir. Ten thousand verification. Then loan release today itself.'),
        ('s1', 'sanju', ML, 'പത്തായിരം? ഉറപ്പാണോടാ?'),
        ('n1', 'nidhin', ML, 'ഇത് ലാസ്റ്റാ.'),
        ('n2', 'nidhin', ML, 'ഓരോ തവണയും പറയും: ഇതാണ് അവസാനത്തേത്.'),
        ('q1', 'sameer', EN, '[urgent] Sir, if you stop now, all previous amount will be lost.'),
        ('n3', 'nidhin', ML, 'നിർത്തിയാൽ… ഇതുവരെ കൊടുത്തതും പോകും.'),
        ('x1', 'operator', EN, 'The number you are calling is switched off.')],
    3: [('n1', 'nidhin', ML, 'അമ്പതിനായിരം. ആരോടും പറഞ്ഞില്ല.'),
        ('a1', 'amma', ML, 'ലോൺ ശരിയായോ മോനേ?'),
        ('n2', 'nidhin', ML, 'ശരിയാകും അമ്മേ.'),
        ('r1', 'reshma', ML, 'നിന്നെപ്പോലെ ഈ മാസം ഇരുപത് പേർ വന്നു.'),
        ('r2', 'reshma', ML, 'നമ്മൾ നോക്കും. പക്ഷേ ഇവർ നമ്പറും അക്കൗണ്ടും ദിവസവും മാറ്റും.'),
        ('n3', 'nidhin', ML, 'ഞാൻ മാത്രമല്ല.'),
        ('n4', 'nidhin', ML, 'അവർ എന്റെ ഡീറ്റെയിൽസ് എല്ലാം എടുത്തു.'),
        ('n5', 'nidhin', ML, 'പക്ഷേ… അവരും കുറേ ഡീറ്റെയിൽസ് എനിക്ക് തന്നിട്ടുണ്ട്.')],
    4: [('n1', 'nidhin', ML, 'ഇത്തവണ… കെണി എന്റേതായിരുന്നു.'),
        ('n2', 'nidhin', ML, 'അവർ ചെയ്തത് ഒന്ന് മാത്രം: പേടിയും ആശയും വിറ്റു.'),
        ('t1', 'reception', ML, 'ഫാസ്ട്രിക്സ്? അങ്ങനെ ഒരു കമ്പനി ഇവിടെ ഇല്ല സാർ.'),
        ('n3', 'nidhin', ML, 'നാൽപത് പേർ. ഒരേ ലെറ്റർ. ഓഫീസ് ഇല്ല.'),
        ('r1', 'reshma', ML, 'നല്ല ഹോംവർക്ക്. പക്ഷേ ഇവർ എവിടെയാണെന്ന് അറിയാതെ ഒന്നും ചെയ്യാൻ പറ്റില്ല.'),
        ('n4', 'nidhin', ML, 'സാർ, പേയ്മെന്റ് ഡൺ. റസീപ്റ്റ് ലിങ്ക് അയക്കുന്നു.'),
        ('n5', 'nidhin', ML, 'നിങ്ങൾ എന്റെ ഡീറ്റെയിൽസ് എടുത്തു. ഇപ്പോ ഞാൻ നിങ്ങളുടേത് എടുത്തു.'),
        ('r2', 'reshma', ML, 'നീ ഇത് ഞങ്ങൾക്ക് തന്നത് നന്നായി. ബാക്കി ഞങ്ങൾ നോക്കാം.'),
        ('r3', 'reshma', ML, 'നാളെ രാവിലെ.')],
    5: [('r1', 'reshma', ML, 'പ്രോസസ്സിംഗ് ഫീസ് വേണോ സാർ?'),
        ('r2', 'reshma', ML, 'ചേച്ചി, ഇനി പൈസ അയക്കണ്ട. ഇത് പോലീസാണ്.'),
        ('n1', 'nidhin', ML, 'ഞാൻ അവരെ കണ്ടുപിടിച്ചു. പൂട്ടിയത് നിയമമാണ്.'),
        ('r3', 'reshma', ML, 'എല്ലാം കിട്ടില്ല. പക്ഷേ ഇനി ആർക്കും ഇവർ ആഡ് ഇടില്ല.'),
        ('a1', 'amma', ML, 'പൈസ പോട്ടെ. നീ തിരിച്ചു വന്നല്ലോ.'),
        ('s1', 'sanju', ML, 'അടുത്ത തവണ ലോൺ വേണേൽ എന്നോട് ചോദിക്ക്.'),
        ('n2', 'nidhin', ML, 'ലോണിന് മുമ്പ് ഫീസ് ചോദിക്കുന്നത് തട്ടിപ്പാണ്. പറ്റിക്കപ്പെട്ടാൽ ഉടൻ ഒന്ന് ഒമ്പത് മൂന്ന് പൂജ്യം വിളിക്കൂ.')],
}
if __name__ == '__main__':
    eps = [int(a) for a in sys.argv[1:]] or sorted(LINES)
    for ep in eps:
        d = f'/home/user/Countdown-/specials/fee/ep{ep:02d}/audio'; os.makedirs(d, exist_ok=True)
        meta = []
        for lid, who, lang, text in LINES[ep]:
            out = f'{d}/{lid}.mp3'; meta.append({'id': lid, 'who': who, 'voice': V[who], 'lang': lang, 'text': text})
            if not os.path.exists(out):
                ok = el.tts(V[who], text, out, lang=lang); print(ep, lid, who, 'ok' if ok else 'FAILED')
        json.dump(meta, open(f'{d}/lines.json', 'w'), ensure_ascii=False, indent=1)
    print('credits', el.credits())
