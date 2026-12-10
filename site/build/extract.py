import json, re, sys

SRC = sys.argv[1]
d = json.load(open(SRC))
by = {p['url'].rstrip('/').split('/')[-1] or 'home': p for p in d}

def body(p):
    t = p['text']
    title = p['title'].split(' – ')[0]
    # skip nav (ends with second "Give ")
    idx = [m.end() for m in re.finditer(r'\bGive ', t)]
    start = idx[1] if len(idx) > 1 else 0
    t = t[start:]
    t = t.replace(title, '', 1).strip()
    t = re.split(r'\b(?:back to|BACK TO)\b', t)[0].strip()
    return t

def img(p):
    ims = [i['url'] for i in p['images'] if 'HGA-pg2' not in i['url'] and 'no-photo' not in i['url']]
    return ims[0] if ims else None

leaders_order = ['juliana-egomi-kolawole','charles-olu-kolawole','lewis-adebayo','deacon-olayemi-olajuyigbe',
 'deaconess-bola-olajuyigbe','deaconess-jane-abiona','deacon-benjamin-abiona','ken-nwocha','deacon-abimbola-adesina',
 'deacon-lawson-john','deaconess-tolulope-lawson-john','deacon-niyi-ajayi','deaconess-taiwo-ajayi','adekunle-ayeni','dotun-adeosun']
leaders = [{'slug': s, 'name': by[s]['title'].split(' – ')[0], 'bio': body(by[s])} for s in leaders_order]

ministries_order = ['childrens-ministry','teenagers-ministry','mens-ministry','womens-ministry','reveille-ministry']
ministries = [{'slug': s, 'name': by[s]['title'].split(' – ')[0], 'desc': body(by[s]), 'img': img(by[s])} for s in ministries_order]

dept_order = ['higher-ground-assembly-choir','evangelism-department','men-of-david','audio-visual-multimedia','the-ushering-department',
 'kingdom-police-department','sunday-school-department','publication-department','the-finance-department','the-protocol-department',
 'transportation-department','the-community-outreach-department','the-welcoming-department','childrens-church','drama-department',
 'higher-ground-assembly-choir-2']
departments = [{'slug': s, 'name': by[s]['title'].split(' – ')[0], 'desc': body(by[s]), 'img': img(by[s])} for s in dept_order]

msgs = []
for s in ['the-month-of-judah-christian-arise','the-month-of-the-balm-of-gilead','the-month-of-divine-victory']:
    p = by[s]
    paras = [x for x in p['paragraphs'] if x not in ('Name *','Email *','Website','Comment *','Comment')]
    msgs.append({'slug': s, 'title': p['title'].split(' – ')[0], 'paras': paras})

pastors = by['our-pastor']['paragraphs']
beliefs = by['beliefs']['paragraphs']
story = by['our-story']['paragraphs']
salv = body(by['salvation-story'])

json.dump(dict(leaders=leaders, ministries=ministries, departments=departments, messages=msgs,
               pastors=pastors, beliefs=beliefs, story=story, salvation=salv), open('content.json','w'), indent=1, ensure_ascii=False)
for l in leaders: print(l['name'], '|', l['bio'][:90])
for m in ministries+departments: print(m['name'], '|', m['img'], '|', m['desc'][:80])
for m in msgs: print(m['title'], len(m['paras']), m['paras'][-1][:100])
print(salv[:200])
