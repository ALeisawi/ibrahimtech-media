# Builds the full lessons list text for every Telegram course post.
import json
def index_text(path='course/lessons.json'):
    d=json.load(open(path))
    lines=['📚 دروس دورة الداشبورد كاملة:']
    for l in d['lessons']:
        lines.append(f"{'🎬' if l['n']==0 else str(l['n'])+'️⃣'} {l['title']}: {l['yt']}")
    lines.append(f"\n▶️ القائمة على يوتيوب: {d['playlist']}\n📅 درس جديد كل يوم")
    return '\n'.join(lines)
if __name__=='__main__': print(index_text())
