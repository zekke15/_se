"""Bounded conversation memory; optional JSON save/load."""
import json
from pathlib import Path
class Memory:
    def __init__(self,max_messages=30):
        if max_messages<2:raise ValueError('max_messages must be >= 2')
        self.max_messages=max_messages
        self.messages=[]
    def add(self,message):
        self.messages.append(message)
        # Trim complete-ish history; system prompt is injected separately.
        if len(self.messages)>self.max_messages:self.messages=self.messages[-self.max_messages:]
    def clear(self):self.messages=[]
    def save(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(self.messages,ensure_ascii=False,indent=2),encoding='utf-8')
    def load(self,path):
        data=json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(data,list) or not all(isinstance(x,dict) and x.get('role') in ('user','assistant','tool') for x in data):raise ValueError('Invalid memory')
        self.messages=data[-self.max_messages:]
