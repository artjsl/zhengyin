import re,json,sys
s=open(sys.argv[1],encoding='utf8').read()
js=re.findall(r'<script>(.*?)</script>',s,re.S)[-1]
lit=r'"((?:[^"\\]|\\.)*)"'
out=[]
def add(x):
    x=json.loads('"'+x+'"') if '\\' in x else x
    if x and x not in out and re.search(r'[A-Za-z]',x): out.append(x)
for m in re.finditer(r'(?<![A-Za-z_])LF?\(\s*'+lit+r'\s*,\s*'+lit,js): add(m.group(2))
for m in re.finditer(r'data-en(?:-ph|-al)?="([^"]*)"',s): add(m.group(1))
for name in ('ART_EN','FIN_EN'):
    a=js.index('const '+name+'={');b=js.index('\n};',a)
    for m in re.finditer(lit,js[a:b]): add(m.group(1))
for m in re.finditer(r'(?:title_en|tip_en|en):'+lit,js): add(m.group(1))
a=js.index('const TONE_NAME_EN=');b=js.index(';',a)
for m in re.finditer(lit,js[a:b]): add(m.group(1))
a=js.index('function toneTip');b=js.index('},{1:',a)
for m in re.finditer(r'\d:'+lit,js[a:b]): add(m.group(1))
for fn in ('const DE=','const SE='):
    a=js.index(fn);b=js.index(':{',a+20)  # en part ends at zh object
    b=js.index('\n :{',a)
    for m in re.finditer(r':'+lit+r'|\?'+lit,js[a:b]):
        add(m.group(1) or m.group(2))
a=js.index('const TONE_NOTE=');b=js.index('};',a)
for m in re.finditer(r'\["[^"]*",'+lit+r'\]',js[a:b]): add(m.group(1))
a=js.index('const LB=');b=js.index('.map(',a)
for m in re.finditer(r'\['+lit+r',\d',js[a:b]): add(m.group(1))
# IOS/VIEWER help (multi-line L)
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'en_strings.json'),'w',encoding='utf8'),ensure_ascii=False,indent=0)
print(len(out), sum(len(x) for x in out),'chars')
