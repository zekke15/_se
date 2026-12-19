"""Bounded tool-calling Agent loop."""
import json
from .tools import TOOL_SCHEMAS,execute_tool
from .memory import Memory
SYSTEM_PROMPT='你是教學用途的 AI Agent。需要精確計算、統計文字或查詢 UTC 時間時使用工具。不得宣稱未執行的工具已執行。'
class Agent:
    def __init__(self,client,memory=None,max_steps=5):
        if max_steps<1:raise ValueError('max_steps must be positive')
        self.client=client;self.memory=memory or Memory();self.max_steps=max_steps;self.trace=[]
    def run(self,user_input):
        self.trace=[]
        self.memory.add({'role':'user','content':user_input})
        for step in range(1,self.max_steps+1):
            messages=[{'role':'system','content':SYSTEM_PROMPT}]+self.memory.messages
            reply=self.client.complete(messages,TOOL_SCHEMAS)
            calls=reply.get('tool_calls') or []
            if not calls:
                answer=reply.get('content') or '(模型未提供回答)'
                self.memory.add({'role':'assistant','content':answer})
                self.trace.append({'step':step,'event':'final','answer':answer})
                return answer
            self.memory.add({'role':'assistant','content':reply.get('content'),'tool_calls':calls})
            for call in calls:
                fn=call.get('function') or {};name=fn.get('name','')
                try:
                    args=json.loads(fn.get('arguments','{}'))
                    result=execute_tool(name,args)
                except (ValueError,TypeError,ZeroDivisionError,OverflowError,SyntaxError) as e:
                    result='TOOL_ERROR: '+str(e)
                self.memory.add({'role':'tool','tool_call_id':call.get('id','missing-id'),'name':name,'content':str(result)})
                self.trace.append({'step':step,'event':'tool','name':name,'result':str(result)})
        answer=f'已達最大執行步數（{self.max_steps}），為安全起見停止。請縮小任務後重試。'
        self.trace.append({'step':self.max_steps,'event':'limit','answer':answer})
        return answer
