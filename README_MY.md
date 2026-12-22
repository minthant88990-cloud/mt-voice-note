# MT Voice Note – Online Web App (V1.0)

## ပါဝင်သောအရာများ
- iPhone Safari အတွက် PWA shell / Add to Home Screen
- Microphone recording, pause, resume, stop
- Recorded audio ကို backend သို့ ပို့ပြီး transcription
- Transcript ကို edit / copy / share
- Audio file ကို download
- App shell ကို service worker ဖြင့် cache လုပ်ထားသည်

## အရေးကြီး
ဒီ package သည် deploy လုပ်နိုင်သော starter project ဖြစ်ပြီး public website အဖြစ် အလိုအလျောက်တင်ပြီးသား မဟုတ်ပါ။ Online transcription အတွက် server နှင့် OpenAI API key လိုအပ်သည်။ API key ကို iPhone HTML/JavaScript ထဲ မထည့်ပါနှင့်။ Server environment variable အဖြစ်သာထားပါ။

## Local run
Python 3.10+ ထည့်သွင်းပြီး project folder ထဲတွင် run ပါ။

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` ထဲက `OPENAI_API_KEY` ကို မိမိ key ဖြင့် ဖြည့်ပါ။ ထို့နောက်—

```bash
export OPENAI_API_KEY="your_api_key_here"
python server.py
```

Browser မှ `http://localhost:8000` ကိုဖွင့်ပါ။ iPhone microphone access အတွက် production မှာ HTTPS မဖြစ်မနေလိုအပ်သည်။

## iPhone သို့တင်ခြင်း
1. Project ကို HTTPS ရရှိသော Python hosting service တစ်ခုတွင် deploy လုပ်ပါ။
2. Hosting service ၏ Environment Variables ထဲ `OPENAI_API_KEY` ထည့်ပါ။
3. iPhone Safari ဖြင့် website ကိုဖွင့်ပါ။
4. Share → Add to Home Screen → Add ကိုနှိပ်ပါ။

## Myanmar language note
အသုံးပြုသော OpenAI `gpt-transcribe` model သည် transcription အတွက် ဖြစ်သော်လည်း လက်ရှိ official language list တွင် Burmese ကို အတိအကျ အတည်ပြုထားသည်ဟု မဆိုနိုင်ပါ။ မြန်မာအသံ sample များဖြင့် လက်တွေ့စမ်းသပ်ပြီး အရည်အသွေးကို စစ်ဆေးရပါမည်။ Prompt သည် မြန်မာ Unicode ဖြင့်ရေးရန် လမ်းညွှန်ပေးသော်လည်း မြန်မာဘာသာကို support လုပ်မည်ဟု အာမမခံနိုင်ပါ။

## Limits / next steps
- Audio upload limit: 25 MB in this starter.
- This version transcribes after Stop (not live streaming).
- Add user authentication, per-user storage, request limits, privacy policy, and abuse protection before public launch.
- Audio is sent to the configured transcription provider when user taps Transcribe.
