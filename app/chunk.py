import re



def build(source,count):
    groups = []
    for c in source:
        key = tuple(c.get(k,"") for k in ("chapter","section","subsection"))
        if not groups or groups[-1][0] != key:
            groups.append((key,[]))
        groups[-1][1].append(c)
    sentences, chunks = [], []
    for key, parts in groups:
        text = ""
        spans = []
        for c in parts:
            if text:
                text += " "
            a = len(text)
            text += c["text"]
            spans.append((a,len(text),c))
        units = []
        for m in re.finditer(r'.+?(?:[.?!…][”"0-9]*(?=\s+[A-ZÀ-ỸĐ])|\n\n|\Z)',text,re.S):
            a,b = m.span()
            while a<b and text[a].isspace(): a+=1
            while b>a and text[b-1].isspace(): b-=1
            if a==b: continue
            loc = [dict(cid=c["id"],page=c["page"],start=max(0,a-i),end=min(b,j)-i)
                   for i,j,c in spans if a<j and b>i]
            unit = dict(id=f"S{len(sentences)+1:06}",text=text[a:b],spans=loc,
                        pages=sorted({x["page"] for x in loc}))
            if count(unit["text"])>768:
                raise ValueError("Kiểm tra câu quá dài: "+str(loc))
            units.append(unit)
            sentences.append(unit)
        def length(arr):
            return count(" ".join(x["text"] for x in arr))
        i=0
        while i<len(units):
            context=[]
            for prev in reversed(units[max(0,i-2):i]):
                trial=[prev]+context
                if length(trial)>50 or length(trial+[units[i]])>512:
                    break
                context=trial
            core=[units[i]]
            i+=1
            while i<len(units) and length(context+core+[units[i]])<=512:
                core.append(units[i])
                i+=1
            chunks.append(dict(id=f"C{len(chunks)+1:05}",section=key,
                               context=[s["id"] for s in context],core=[s["id"] for s in core],
                               tokens=length(context+core),overlap=length(context)))
    assert [s["id"] for s in sentences]==[i for c in chunks for i in c["core"]]
    return sentences,chunks
