"""Whitelisted tools. No eval, shell, or arbitrary file access."""
import ast
import operator
from datetime import datetime, timezone

OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow}
UNARY={ast.UAdd:operator.pos,ast.USub:operator.neg}
def calculate(expression:str):
    if len(expression)>120: raise ValueError('Expression too long')
    node=ast.parse(expression,mode='eval')
    def visit(n,depth=0):
        if depth>15:raise ValueError('Expression too deep')
        if isinstance(n,ast.Expression):return visit(n.body,depth+1)
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            if abs(n.value)>1e12:raise ValueError('Number too large')
            return n.value
        if isinstance(n,ast.UnaryOp) and type(n.op) in UNARY:return UNARY[type(n.op)](visit(n.operand,depth+1))
        if isinstance(n,ast.BinOp) and type(n.op) in OPS:
            a,b=visit(n.left,depth+1),visit(n.right,depth+1)
            if isinstance(n.op,ast.Pow) and (abs(b)>12 or abs(a)>1e6):raise ValueError('Power too large')
            value=OPS[type(n.op)](a,b)
            if abs(value)>1e15:raise ValueError('Result too large')
            return value
        raise ValueError('Unsupported expression')
    return str(visit(node))

def word_count(text:str):
    return str(len(text.split()))

def utc_time():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

TOOL_SCHEMAS=[
 {'type':'function','function':{'name':'calculator','description':'Evaluate a safe arithmetic expression','parameters':{'type':'object','properties':{'expression':{'type':'string'}},'required':['expression'],'additionalProperties':False}}},
 {'type':'function','function':{'name':'word_count','description':'Count whitespace-separated words in text','parameters':{'type':'object','properties':{'text':{'type':'string'}},'required':['text'],'additionalProperties':False}}},
 {'type':'function','function':{'name':'utc_time','description':'Get current UTC time','parameters':{'type':'object','properties':{},'additionalProperties':False}}},
]
def execute_tool(name,args):
    if not isinstance(args,dict):raise ValueError('Tool arguments must be an object')
    if name=='calculator' and set(args)=={'expression'} and isinstance(args['expression'],str):return calculate(args['expression'])
    if name=='word_count' and set(args)=={'text'} and isinstance(args['text'],str):return word_count(args['text'])
    if name=='utc_time' and not args:return utc_time()
    raise ValueError('Unknown tool or invalid arguments')
