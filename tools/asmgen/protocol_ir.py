"""Typed, shared descriptions for multi-service bytecode protocols.

A graph is cut only at existing semantic C calls. Locals crossing those cuts
have a declared, bounded native scratch layout. Owning temporaries are linear;
null resources and exceptional values require explicit cleanup on error edges.
The backend emits LLVM for computation and ownership, assembly for C boundaries.
"""
from dataclasses import dataclass,field
import inspect
from ir import CompileError,Operand

V='value'; P='pointer'; N='i64'; W='i32'; B='i1'
SIZES={V:16,P:8,N:8,W:4,B:1}

def location():
    f=inspect.currentframe().f_back
    while f and f.f_code.co_filename==__file__:f=f.f_back
    return (f.f_code.co_filename,f.f_lineno) if f else (__file__,1)

@dataclass(frozen=True)
class E:
    type:str
    op:str
    args:tuple=()

@dataclass(eq=False)
class Block:
    id:int
    name:str
    instructions:list=field(default_factory=list)
    terminator:object=None

@dataclass
class Node:
    op:str
    args:tuple=()
    source:tuple=field(default_factory=location)

@dataclass(frozen=True)
class Signature:
    symbol:str
    result:str|None
    args:tuple=()
    consumes:tuple=()
    resource:str|None=None
    context:bool=False

# Only fixed semantic services are callable. No generic bytecode dispatcher.
SIG={}
def service(key,symbol,result,args=(),consumes=(),resource='auto',context=False):
    if resource=='auto':resource='value' if result==V else None
    SIG[key]=Signature(symbol,result,tuple(args),tuple(consumes),resource,context)

class Graph:
    dialect='protocol'
    def __init__(self,spec):
        self.spec=spec;self.blocks=[];self.locals={};self.resources={};self.calls=[]
        self.current=self.block('start');self.inputs=tuple(Operand(i) for i in range(spec.pop))
        self.phase='';self.entry_abi='stack';self.release_stage=0;self.fields={}
        self.borrow_roots=frozenset();self.consumed_slots=frozenset()
        self.stack_reads=set();self.stack_writes=set();self.decoders=[]
    @property
    def entry(self):return self.blocks[0]
    def block(self,name):
        b=Block(len(self.blocks),name);self.blocks.append(b);return b
    def at(self,b):self.current=b;return self
    def emit(self,op,*args):
        assert self.current.terminator is None
        self.current.instructions.append(Node(op,args));return self
    def end(self,op,*args):
        assert self.current.terminator is None
        self.current.terminator=Node(op,args)
    def jump(self,b):self.end('jump',b)
    def branch(self,e,yes,no):
        assert e.type==B;self.end('branch',e,yes,no)
    def guard(self,e,error):
        yes=self.block('guard');self.branch(e,yes,error);self.at(yes)
    def const(self,x,t=N):return E(t,'const',(x,))
    def var(self,name):return E(self.locals[name],'var',(name,))
    def set(self,name,e,borrow=False):
        if name in self.locals and self.locals[name]!=e.type:raise CompileError('protocol local changes type: '+name)
        self.locals[name]=e.type
        if not borrow and e.op=='var' and e.args[0] in self.resources:self.resources[name]=self.resources[e.args[0]]
        self.emit('set',name,e,borrow);return self.var(name)
    def cell(self,name,e,owning):
        assert self.locals[name]==V and e.type==V
        self.emit('cell_store',name,e,owning)
    def declare(self,name,t):
        assert name not in self.locals;self.locals[name]=t;return self.var(name)
    def value(self,payload=0,tag=3):return E(V,'pair',(self.const(payload),self.const(tag)))
    def pair(self,payload,tag):return E(V,'pair',(self.cast(payload,N),self.cast(tag,N)))
    def bits(self,v):assert v.type==V;return E(N,'lane',(v,0))
    def tag(self,v):assert v.type==V;return E(N,'lane',(v,1))
    def cast(self,e,t,signed=False):return e if e.type==t else E(t,'cast',(e,signed))
    def binary(self,op,a,b):
        if not isinstance(b,E):b=self.const(b,a.type)
        assert a.type==b.type and a.type in (N,W,B);return E(a.type,op,(a,b))
    def cmp(self,op,a,b):
        if not isinstance(b,E):b=self.const(b,a.type)
        assert a.type==b.type;return E(B,'cmp',(op,a,b))
    def eq(self,a,b):return self.cmp('eq',a,b)
    def ne(self,a,b):return self.cmp('ne',a,b)
    def vm(self,offset):
        assert offset%16==0;self.stack_reads.add(offset);return E(V,'vm',(offset,))
    def top(self):return E(P,'register',('sp',))
    def pc(self):return E(N,'register',('pc',))
    def reg(self,bank):return E(P,'register',(bank,))
    def addptr(self,p,offset):
        assert p.type==P
        if not isinstance(offset,E):offset=self.const(offset)
        return E(P,'address',(p,self.cast(offset,N,True)))
    def fieldptr(self,name):assert name in self.locals;return E(P,'local_address',(name,))
    def load(self,p,t=V):assert p.type==P;return E(t,'load',(p,))
    def write(self,p,e,move=True):assert p.type==P;self.emit('write',p,e,move)
    def putvm(self,offset,e):
        assert e.type==V and offset%16==0;self.stack_writes.add(offset);self.emit('putvm',offset,e)
    def sp(self,delta):self.emit('sp',delta)
    def setpc(self,e):assert e.type==N;self.emit('pc',e)
    def decode(self,kind,name):
        assert kind in ('u8','u16','u32','i32');self.decoders.append(kind)
        return self.set(name,E(W,'decode',(kind,)))
    def call(self,key,*args,out=None):
        sig=SIG[key]
        if tuple(e.type for e in args)!=sig.args:raise CompileError(f'{self.spec.name}: C service argument types: {key}')
        nextblock=self.block('after_'+key)
        if sig.result:
            assert out is not None
            if out in self.locals and self.locals[out]!=sig.result:raise CompileError('C result changes local type')
            self.locals[out]=sig.result
            if sig.resource:self.resources[out]=sig.resource
        else:assert out is None
        self.end('call',key,tuple(args),out,nextblock);self.calls.append(self.current)
        self.at(nextblock)
        if out:self.emit('result',out,key)
        return self.var(out) if out else None
    def consume(self,e,reason='exception'):self.emit('consume',e,reason)
    def null(self,e):self.emit('null_resource',e)
    def retain(self,v,out):
        v=self.set(out,v,borrow=True);self.resources[out]='value';self.emit('retain',v);return v
    def release(self,v):
        assert v.type==V
        snap=self.set('_released',v,borrow=True);self.consume(v,'release')
        ref,done=self.block('release_reference'),self.block('released')
        self.branch(self.cmp('slt',self.tag(snap),0),ref,done)
        self.at(ref)
        countptr=self.addptr(self.cast(self.bits(snap),P),-4)
        count=self.set('_count',self.binary('sub',self.load(countptr,W),1))
        self.write(countptr,count,False)
        dead=self.block('destroy_reference');self.branch(self.cmp('sle',count,0),dead,done)
        self.at(dead);self.call('destroy',snap);self.jump(done)
        self.at(done)
    def error(self):self.end('error')
    def finish(self):self.end('finish')
    def check(self,v,error):
        condition=self.ne(self.tag(v),6) if v.type==V else self.cmp('sge',v,0)
        self.guard(condition,error)
    def check_value(self,key,*args,out):
        value=self.call(key,*args,out=out);error=self.block('exception_'+out)
        self.check(value,error);success=self.current
        self.at(error);self.release(value);self.error();self.at(success);return value
    def offsets(self):
        result={};offset=0
        for name,t in self.locals.items():
            offset=(offset+7)//8*8;result[name]=offset;offset+=SIZES[t]
        return result,max(16,(offset+15)//16*16)
    def verify(self):
        blocks=set(self.blocks);pred={b:set() for b in blocks}
        for b in self.blocks:
            if not b.terminator:raise CompileError(f'{self.spec.name}: unfinished protocol block {b.name}')
            for t in successors(b):
                if t not in blocks:raise CompileError('foreign protocol edge')
                pred[t].add(b)
        reached=set();todo=[self.entry]
        while todo:
            b=todo.pop()
            if b in reached:continue
            reached.add(b);todo.extend(successors(b))
        if reached!=blocks:raise CompileError(f'{self.spec.name}: unreachable protocol blocks')
        dom={b:({b} if b is self.entry else set(blocks)) for b in blocks}
        changed=True
        while changed:
            changed=False
            for b in self.blocks[1:]:
                new={b}|set.intersection(*(dom[p] for p in pred[b]))
                if new!=dom[b]:dom[b]=new;changed=True
        # Definite initialization uses intersection across loops/call continuations.
        initialized={b:set(self.locals) for b in blocks};initialized[self.entry]=set()
        def defs(b,values):
            values=set(values)
            for i in b.instructions:
                if i.op in ('set','result','external_result','cell_store','external_cell'):values.add(i.args[0])
            # A consuming coercion call invalidates its input cells. Only the
            # declared external result makes the C-written output readable.
            term=b.terminator
            if term.op=='call':
                cells={'local_add':('cell0','cell1'),'local_concat':('cell0','cell1'),'local_inc':('cell0',),'local_dec':('cell0',)}
                values-=set(cells.get(term.args[0],()))
            return values
        changed=True
        while changed:
            changed=False
            for b in self.blocks[1:]:
                new=set.intersection(*(defs(p,initialized[p]) for p in pred[b]))
                if new!=initialized[b]:initialized[b]=new;changed=True
        def check_expr(e,live):
            if not isinstance(e,E):return
            if e.op in ('var','local_address') and e.args[0] not in self.locals:raise CompileError('unknown protocol local')
            if e.op=='var' and e.args[0] not in live:raise CompileError(f'{self.spec.name}: uninitialized protocol local {e.args[0]}')
            if e.op=='load' and e.args[0].op=='local_address' and e.args[0].args[0] not in live:raise CompileError('read from uninitialized scratch cell')
            for a in e.args:check_expr(a,live)
        for b in self.blocks:
            live=set(initialized[b])
            for i in b.instructions:
                for e in i.args:check_expr(e,live)
                if i.op in ('set','result','external_result','cell_store','external_cell'):live.add(i.args[0])
            t=b.terminator
            for e in t.args:
                if isinstance(e,tuple):
                    for v in e:check_expr(v,live)
                else:check_expr(e,live)
            if t.op=='call':
                key,args,out,_=t.args
                if key not in SIG or tuple(e.type for e in args)!=SIG[key].args:raise CompileError('invalid C protocol signature')
        # Owning C results/resources survive calls in named scratch cells.
        # Require equal ownership at joins and consume every temporary on exit.
        def field(e):return e.args[0] if isinstance(e,E) and e.op=='var' else None
        def cell_field(e):
            if isinstance(e,E) and e.op=='load' and e.args[0].op=='local_address':return 'cell:'+e.args[0].args[0]
            return None
        cell_services={'local_add':('cell0','cell1'),'local_inc':('cell0',),'local_dec':('cell0',)}
        def check_cell_call(key,args):
            names=cell_services[key];offsets,_=self.offsets()
            if any(self.locals.get(n)!=V or offsets[n]!=16*j for j,n in enumerate(names)):raise CompileError('invalid C scratch cell layout')
            end=E(P,'address',(E(P,'local_address',('cell0',)),E(N,'const',(16*len(names),))))
            if args!=(end,):raise CompileError('invalid C scratch cell boundary')
        def owned_reads(e,live):
            if not isinstance(e,E):return
            name=field(e)
            if name in self.resources and name not in live:raise CompileError(f'{self.spec.name}: read after temporary transfer: {name}')
            for v in e.args:owned_reads(v,live)
        def guard_proof(block,name,tag):
            for before in self.blocks:
                t=before.terminator
                if t.op!='branch':continue
                cond=t.args[0]
                if cond.op!='cmp':continue
                op,left,right=cond.args
                target=left.args[0] if tag==6 and left.op=='lane' and left.args[1]==1 else left
                if field(target)!=name or right.op!='const' or right.args[0]!=tag or op not in ('eq','ne'):continue
                edge=1 if op=='eq' else 2
                pending=[self.entry];seen=set()
                while pending:
                    node=pending.pop()
                    if node in seen:continue
                    seen.add(node)
                    for j,nxt in enumerate(successors(node)):
                        if node is before and j==edge-1:continue
                        pending.append(nxt)
                if block not in seen:return True
            return False
        states={self.entry:frozenset()};pending=[self.entry]
        while pending:
            block=pending.pop(0);live=set(states[block])
            def take(e):
                name=cell_field(e) or field(e)
                if name in self.resources or name and name.startswith('cell:'):
                    if name not in live:raise CompileError(f'{self.spec.name}: temporary already consumed: {name}')
                    live.remove(name)
            for node in block.instructions:
                a=node.args
                if node.op=='set':
                    name,e,borrow=a;owned_reads(e,live)
                    if not borrow and name in self.resources:
                        if name in live and field(e)!=name:raise CompileError(f'{self.spec.name}: overwrites owning temporary: {name}')
                        take(e);live.add(name)
                elif node.op=='cell_store':
                    name,e,owning=a;owned_reads(e,live)
                    if self.locals.get(name)!=V or e.type!=V:raise CompileError('invalid owning scratch cell')
                    token='cell:'+name
                    if token in live:raise CompileError('overwrites owning scratch cell')
                    if owning:take(e);live.add(token)
                elif node.op=='external_cell':
                    name,key=a
                    if key not in cell_services or name!='cell0':raise CompileError('invalid external value cell')
                    writers=[p for p in self.blocks if p.terminator.op=='call' and p.terminator.args[0]==key and p.terminator.args[3] in dom[block]]
                    if not writers:raise CompileError('external cell has no matching C writer')
                    for writer in writers:check_cell_call(key,writer.terminator.args[1])
                    token='cell:'+name
                    if token in live:raise CompileError('external cell overwrites an owner')
                    live.add(token)
                elif node.op=='external_result':
                    name,key=a
                    if key!='build_args' or self.locals.get(name)!=W:raise CompileError('invalid external out-parameter')
                    if not any(p.terminator.op=='call' and p.terminator.args[0]==key and any(e.op=='local_address' and e.args==(name,) for e in p.terminator.args[1]) for p in self.blocks if p.terminator.op=='call' and p.terminator.args[3] in dom[block]):raise CompileError('external result has no matching C writer')
                elif node.op=='result':
                    name,key=a
                    if SIG[key].resource:
                        if name in live:raise CompileError('C result overwrites owning temporary '+name)
                        live.add(name)
                elif node.op=='retain':
                    name=field(a[0])
                    if name in live:raise CompileError('retaining already-owned temporary')
                    live.add(name)
                elif node.op in ('consume','null_resource'):
                    e=a[0];name=field(e)
                    if cell_field(e):take(e)
                    elif name in self.resources:
                        if node.op=='null_resource' and not guard_proof(block,name,0):raise CompileError('null resource discard needs a zero guard')
                        if node.op=='consume' and a[1]=='exception' and not guard_proof(block,name,6):raise CompileError('exception discard needs its tag guard')
                        take(e)
                elif node.op=='putvm':owned_reads(a[1],live);take(a[1])
                elif node.op=='write':
                    owned_reads(a[0],live);owned_reads(a[1],live)
                    if a[2]:take(a[1])
                else:
                    for e in a:owned_reads(e,live)
            term=block.terminator
            if term.op=='call':
                key,args,_,_=term.args
                for e in args:owned_reads(e,live)
                for index in SIG[key].consumes:take(args[index])
                if key in cell_services:
                    check_cell_call(key,args)
                    for name in cell_services[key]:take(self.load(self.fieldptr(name)))
            elif term.op=='branch':owned_reads(term.args[0],live)
            if term.op in ('finish','error') and live:raise CompileError(f'{self.spec.name}: owning temporaries escape: {sorted(live)}')
            for target in successors(block):
                candidate=frozenset(live)
                if target in states:
                    if states[target]!=candidate:raise CompileError(f'{self.spec.name}: temporary ownership differs at {target.name}: {states[target]} != {candidate}')
                else:states[target]=candidate;pending.append(target)
        return self

def successors(b):
    t=b.terminator
    return (t.args[0],) if t.op=='jump' else t.args[1:] if t.op=='branch' else (t.args[3],) if t.op=='call' else ()

service('destroy','js_asm_destroy_value',None,(V,))
