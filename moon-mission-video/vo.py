import json,subprocess,base64,sys
L=["ഒരു പുലർകാലം. വിക്ഷേപണത്തറയിൽ ആകാശത്തേക്ക് മുഖമുയർത്തി നിൽക്കുകയാണ് ഈ റോക്കറ്റ്. മനുഷ്യന്റെ എക്കാലത്തെയും വലിയൊരു സ്വപ്നത്തിലേക്കാണ് ഇന്നത്തെ നമ്മുടെ യാത്ര... ചന്ദ്രനിലേക്ക്.",
"ഭൂമിയെ വിറപ്പിച്ചുകൊണ്ട് അത് ഉയരുകയാണ്. നോക്കിനിൽക്കെ മേഘങ്ങളും പിന്നിട്ട്, നീലാകാശത്തിനും അപ്പുറത്തേക്ക്.",
"താഴെ, നമ്മുടെ ഭൂമി. ഇന്ധനം എരിഞ്ഞുതീർന്ന ബൂസ്റ്ററുകൾ ഇതാ വിടപറയുന്നു. ദൗത്യം പൂർത്തിയാക്കി, അവ ഭൂമിയിലേക്ക് തന്നെ മടങ്ങുകയാണ്.",
"അടുത്ത ഊഴം ഒന്നാം സ്റ്റേജിന്റേതാണ്. അതും വേർപെട്ട് താഴേക്ക് വീഴുമ്പോൾ, രണ്ടാം സ്റ്റേജിന്റെ എൻജിൻ ജ്വലിച്ചുതുടങ്ങുന്നു.",
"ഇനി വായുവില്ല, കാറ്റില്ല. അതുകൊണ്ട് ഈ കവചത്തിന്റെ ആവശ്യവുമില്ല. ഒരു പൂമൊട്ട് വിടരുന്നതുപോലെ, അത് തുറക്കുകയാണ്.",
"ലാൻഡർ ഇതാ സ്വതന്ത്രമാകുന്നു. സോളാർ ചിറകുകൾ വിരിച്ച്, ഇനിയങ്ങോട്ട് അതിന്റെ ഏകാന്ത സഞ്ചാരം.",
"പിന്നിൽ, നമ്മൾ ജനിച്ചു ജീവിക്കുന്ന ആ നീലഗോളം. മുന്നിൽ, മൂന്നുലക്ഷത്തി എൺപത്തിനാലായിരം കിലോമീറ്റർ അകലെ, അമ്പിളിമാമൻ.",
"ഒടുവിൽ, ചന്ദ്രന്റെ ഭ്രമണപഥത്തിൽ. ഗർത്തങ്ങൾ നിറഞ്ഞ, നിശ്ശബ്ദമായ മറ്റൊരു ലോകം.",
"വേഗത കുറച്ച്, പതിയെ, വളരെ പതിയെ താഴേക്ക്. ഓരോ നിമിഷവും നിർണായകമാണ്.",
"കോടാനുകോടി വർഷങ്ങളായി ഉറങ്ങിക്കിടന്ന ഈ പൊടിമണ്ണിൽ, ഭൂമിയിൽ നിന്നൊരു അതിഥി കാലുകുത്തിയിരിക്കുന്നു. അകലെ, ആകാശത്ത് നോക്കൂ... അതാ, നമ്മുടെ ഭൂമി."]
json.dump(L,open('vo/lines.json','w'),ensure_ascii=False)
if __name__=='__main__':
    txt="[calm, warm, reflective storytelling] "+"\n\n".join(L); print(len(txt),'chars')
    json.dump({"text":txt,"model_id":"eleven_v3","language_code":"ml","voice_settings":{"stability":.5}},open('vo/req.json','w'),ensure_ascii=False)
    r=subprocess.run(['curl','-s','-m','110','-w','%{http_code}','-o','vo/res.json','-H','content-type: application/json','-H','xi-api-key: dummy','--data-binary','@vo/req.json','https://api.elevenlabs.io/v1/text-to-speech/SwnikhyTiSvP1pbTn2JZ/with-timestamps?output_format=mp3_44100_128'],capture_output=True,text=True); print(r.stdout)
    if r.stdout!='200': print(open('vo/res.json').read()[:500]); sys.exit()
    d=json.load(open('vo/res.json')); open('vo/all.mp3','wb').write(base64.b64decode(d['audio_base64'])); a=d['alignment']; c=''.join(a['characters']); p=0; T=[]
    for l in L:
        i=c.find(l[:12],p); j=i+len(l)-1; T.append([a['character_start_times_seconds'][i],a['character_end_times_seconds'][j]]); p=j
    json.dump(T,open('vo/times.json','w')); print([[round(x,2) for x in t]+[round(t[1]-t[0],1)] for t in T])
