import unittest,tempfile
from pathlib import Path
from src.agent import Agent
from src.llm_client import DemoClient
from src.memory import Memory
class AgentTests(unittest.TestCase):
    def test_tool_loop(self):
        a=Agent(DemoClient());answer=a.run('計算 2+3*4')
        self.assertIn('14',answer)
        self.assertEqual(a.trace[0]['event'],'tool')
        self.assertEqual(a.trace[-1]['event'],'final')
    def test_simple_answer(self):
        a=Agent(DemoClient());self.assertIn('離線示範',a.run('你好'))
    def test_step_limit(self):
        a=Agent(DemoClient(),max_steps=1)
        self.assertIn('最大執行步數',a.run('計算 1+1'))
    def test_memory_save_load(self):
        m=Memory(max_messages=3);m.add({'role':'user','content':'hello'})
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'history.json';m.save(f)
            n=Memory();n.load(f);self.assertEqual(n.messages,m.messages)
    def test_bounded_memory(self):
        m=Memory(max_messages=2)
        for i in range(4):m.add({'role':'user','content':str(i)})
        self.assertEqual(len(m.messages),2)
    def test_bad_tool_arguments(self):
        class BadClient:
            def complete(self,messages,tools):
                if messages[-1]['role']=='tool':return {'role':'assistant','content':messages[-1]['content']}
                return {'role':'assistant','content':None,'tool_calls':[{'id':'x','function':{'name':'calculator','arguments':'{"expression":"1/0"}'}}]}
        a=Agent(BadClient());self.assertIn('TOOL_ERROR',a.run('test'))
