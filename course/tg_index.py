# Builds the full lessons list text for every Telegram course post.
# Only lessons already public (pub <= today, Riyadh) are listed.
import json,datetime
def index_text(path='course/lessons.json',today=None):
    d=json.load(open(path,encoding='utf-8'))
    today=today or (datetime.datetime.utcnow()+datetime.timedelta(hours=3)).date().isoformat()
    lines=['📚 دروس دورة الداشبورد كاملة:']
    for l in d['lessons']:
        if l.get('pub','0')>today: continue
        lines.append(f"{'🎬' if l['n']==0 else str(l['n'])+'️⃣'} {l['title']}: {l['yt']}")
    lines.append(f"\n▶️ القائمة على يوتيوب: {d['playlist']}\n📅 درس جديد كل يوم")
    return '\n'.join(lines)
if __name__=='__main__': print(index_text())
