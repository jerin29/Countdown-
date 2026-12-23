# ഫിനാലെ വോട്ട് ബോട്ട് ഡിറ്റക്ടർ (Vote bot detector demo)

റിയാലിറ്റി ഷോ ഫിനാലെ വോട്ടിങ്ങിലെ ബോട്ട് / ഫേക്ക് വോട്ടുകൾ കണ്ടുപിടിക്കുന്ന ഒരു ഡെമോ.
ഇതിലെ ഡാറ്റ മുഴുവൻ സാങ്കൽപ്പികമാണ് (synthetic). യഥാർത്ഥ വോട്ടുകൾ കാണാനും പരിശോധിക്കാനും
പറ്റുന്നത് വോട്ടിങ് നടത്തുന്ന പ്ലാറ്റ്‌ഫോമിന് മാത്രമാണ്. അവരുടെ വോട്ട് ലോഗിൽ ഇതേ രീതി പ്രയോഗിക്കാം.

## ഫയലുകൾ

- `index.html`: ബ്രൗസറിൽ തുറന്നാൽ മതി. 6,000 യഥാർത്ഥ വോട്ടർമാരെയും ഒരു ബോട്ട് ഫാമിനെയും
  സിമുലേറ്റ് ചെയ്ത് ഓരോ അക്കൗണ്ടിനും സംശയ സ്കോർ കൊടുക്കുന്നു. ബോട്ടുകളുടെ എണ്ണം, മിടുക്ക്,
  threshold, signals എന്നിവ മാറ്റി നോക്കാം. സ്വന്തം CSV-യും പരിശോധിക്കാം.
- `detector.py`: അതേ നിയമങ്ങൾ കമാൻഡ് ലൈനിൽ (Python 3.9+, ലൈബ്രറികൾ വേണ്ട).

```bash
python3 detector.py simulate sample.csv                 # ഡെമോ വോട്ട് ലോഗ്
python3 detector.py detect sample.csv --out flagged.csv # പരിശോധിക്കുക
python3 detector.py detect sample.csv --threshold 50 --signals new,dev,dc
```

CSV കോളങ്ങൾ: `account_id, contestant, timestamp, device_id, ip, account_created`
(ഐച്ഛികം: `ip_type`, `is_bot`).

## സൂചനകൾ (signals) and weights

| Signal | Weight | Rule |
|---|---|---|
| new | 25 | account created < 72 h before its first vote |
| dev | 30 | device shared by 3+ accounts, full at 10+ |
| dc | 30 | datacenter or VPN IP |
| crowd | 15 | IP shared by 15+ accounts, full at 45+ (mobile CGNAT puts many real users on one IP, so this starts high) |
| reg | 25 | coefficient of variation of gaps between votes < 0.35 |
| fast | 15 | mean gap between votes < 3 s |
| max | 5 | used all 10 votes |

Score = sum of weight × strength, capped at 100. Accounts at or above the threshold
(default 30) have all their votes removed from the recount.

## What the demo shows

- Naive bots (emulators, datacenter IPs, fresh accounts, metronome timing) are caught at almost
  any threshold.
- Smart bots (aged accounts, residential proxies, random timing) slip past a threshold of 50 and
  are caught at about 30 mainly because many accounts share each device. A small farm that spreads
  across more devices gets past this too: rule-based checks alone are not enough.
- Lowering the threshold catches more bots (recall) but starts flagging real voters such as
  families sharing a phone, or people who made a new account to vote (precision).
- The real fix is prevention at the platform: OTP per vote, one account per SIM, device
  attestation (Play Integrity / App Attest), CAPTCHA on datacenter and VPN traffic, and rate limits.
