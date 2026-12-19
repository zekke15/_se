"""CLI entrypoint. Run: python -m src.app --demo"""
import argparse,os
from .agent import Agent
from .llm_client import APIClient,DemoClient,APIError
from .memory import Memory
def main():
    parser=argparse.ArgumentParser(description='Week12 LLM-to-Agent learning lab')
    parser.add_argument('--demo',action='store_true',help='offline mock, no API key required')
    parser.add_argument('--once',help='run a single prompt then exit')
    parser.add_argument('--max-steps',type=int,default=5)
    parser.add_argument('--memory-file',help='optional local JSON memory file')
    args=parser.parse_args()
    try:
        memory=Memory()
        if args.memory_file and os.path.exists(args.memory_file):memory.load(args.memory_file)
        agent=Agent(DemoClient() if args.demo else APIClient(),memory,args.max_steps)
        print('Week12 Agent | 模式：'+('離線示範' if args.demo else '真實 API'))
        while True:
            if args.once is not None:prompt=args.once
            else:
                try:prompt=input('\n你：').strip()
                except (EOFError,KeyboardInterrupt):break
            if prompt.lower() in ('exit','quit'):break
            if prompt.lower()=='clear':memory.clear();print('已清除記憶');continue
            if not prompt:
                if args.once is not None:break
                continue
            try:
                print('Agent：'+agent.run(prompt))
                for event in agent.trace:print('  [trace]',event)
            except APIError as e:print('API 錯誤：'+str(e))
            if args.memory_file:memory.save(args.memory_file)
            if args.once is not None:break
    except (ValueError,OSError) as e:
        parser.exit(2,'設定錯誤：'+str(e)+'\n')
if __name__=='__main__':main()
