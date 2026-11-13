"""LLVM region compiler for typed multi-service protocols.

Existing C services are reached through fixed thin bridges. LLVM regions never
call C or allocate a native frame; scratch is allocated/released at audited
jump boundaries. All computation, tag tests, loops and refcounts remain IR.
"""
from frames import publish_state

from copy import copy
from ir import I64,I32
from protocol_ir import V,P,N,W,B,SIZES,SIG,successors

LLVM={V:'{i64,i64}',P:'ptr',N:'i64',W:'i32',B:'i1'}

def phase_name(spec,b):return 'qjs_bc_resume_protocol_'+str(b.id)+'_'+spec.name

def add(module,graph,cached,aux_only=False):
    from backend import Function
    graph.verify()
    offsets,size=graph.offsets()
    if not aux_only:
        primary=copy(graph);primary.phase='entry';primary.entry_abi='stack'
        f=Function(module,primary,cached);f.output_cached=False
        f.lines.append(f'define hidden void @{f.name}(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) #0 !dbg {f.subprogram} {{')
        f.lines.append('entry:');f.root_cfi();f.locate(graph.entry.instructions[0].source if graph.entry.instructions else graph.entry.terminator.source)
        offsets,size=graph.offsets()
        if cached:
            f.asm(['stp x0, x1, [x21, #-16]'])
        f.terminal('protocol_enter',[f'sub sp, sp, #{size}','mov x2, sp','b '+module.symbol(phase_name(graph.spec,graph.entry))])
        f.lines.append('}')
        publish(module,f,graph,cached,[],{'frame_bytes':size,'primary':True})
        if cached:return
    entries=[graph.entry,*[b.terminator.args[3] for b in graph.calls]]
    for entry in entries:
        program=copy(graph);program.phase=str(entry.id);program.entry_abi='protocol';program.blocks=graph.blocks
        f=Function(module,program,False);f.output_cached=False
        compiler=Region(f,graph,entry);compiler.lower();publish(module,f,graph,False,compiler.decoders,{'frame_bytes':size,'primary':False})


def publish(module,f,g,cached,decoders,extra):
    width={'u8':('ldrb',1),'u16':('ldrh',2),'u32':('ldr',4),'i32':('ldr',4)}
    addresses=set(g.stack_reads)|set(g.stack_writes)|{0}
    def scan(e):
        from protocol_ir import E
        if not isinstance(e,E):return
        if e.op=='address' and e.args[0].op=='register' and e.args[0].args==('sp',) and e.args[1].op=='const':addresses.add(e.args[1].args[0])
        for arg in e.args:scan(arg)
    for b in g.blocks:
        for node in [*b.instructions,b.terminator]:
            for arg in node.args:
                if isinstance(arg,tuple):
                    for item in arg:scan(item)
                else:scan(arg)
    metadata={'name':f.name,'opcode':g.spec.name,'inbound_cached':cached,'continuation':not extra['primary'],
      'entry_abi':'stack' if extra['primary'] else 'protocol','phase':f.p.phase,'output_cached':False,
      'pop':g.spec.pop,'push':g.spec.physical_push,'pc_advance':sum(width[d][1] for d in decoders),
      'decoder':g.spec.decoder,'decoder_mode':'advance','decoder_parts':[width[d] for d in decoders],
      'value_size':16,'vm_read_depth':max([g.spec.pop,*[-o//16 for o in g.stack_reads],1]),
      'vm_read_slots':None,'vm_writes':sorted({o+k for o in g.stack_writes for k in (0,8)}|({-16,-8} if cached else set())),
      'bank_reads':[],'vm_top':True,'pc_snapshot':True,'stack_selection':True,
      'native_stack_bytes':0 if extra['primary'] else extra['frame_bytes'],'state_source':'current',
      'protocol_frame_bytes':extra['frame_bytes'],'protocol_vm_addresses':sorted(addresses),'exits':f.exits}
    metadata['bank_reads']=[{'register':'x25','bank':'locals','fixed_index':None,'root_offset':None,'indexed':g.spec.name in ('inc_loc','dec_loc','add_loc'),'writable':g.spec.name in ('inc_loc','dec_loc','add_loc')}]
    module.functions.append('\n'.join(f.lines));module.manifest.append(metadata)
    module.source_map[f.name]={'opcode':g.spec.name,'blocks':[{'id':b.id,'name':b.name} for b in g.blocks]}

class Region:
    def __init__(self,f,g,entry):
        self.f=f;self.g=g;self.entry=entry;self.offsets,self.size=g.offsets();self.decoders=[]
        self.f.native_stack_bytes=self.size
    def assign(self,text):return self.f.assign(self.f.temp(),text)
    def load(self,p,t):return self.assign(f'load {LLVM[t]}, ptr {p}, align {min(SIZES[t],8)}')
    def store(self,p,t,v):self.f.out(f'store {LLVM[t]} {v}, ptr {p}, align {min(SIZES[t],8)}')
    def expr(self,e):
        t,op,a=e.type,e.op,e.args
        if op=='entry_word':return self.assign('trunc i64 %entry_payload to i32')
        if op=='const':return 'null' if t==P and a[0]==0 else str(int(a[0]))
        if op=='var':return self.load(self.f.gep('%work',self.offsets[a[0]]),t)
        if op=='local_address':return self.f.gep('%work',self.offsets[a[0]])
        if op=='pair':
            x=self.assign(f'insertvalue {{i64,i64}} poison, i64 {self.expr(a[0])}, 0')
            return self.assign(f'insertvalue {{i64,i64}} {x}, i64 {self.expr(a[1])}, 1')
        if op=='lane':return self.assign(f'extractvalue {{i64,i64}} {self.expr(a[0])}, {a[1]}')
        if op=='cast':
            v=self.expr(a[0]);s=a[0].type
            code='ptrtoint' if s==P else 'inttoptr' if t==P else 'sext' if a[1] and SIZES[s]<SIZES[t] else 'zext' if SIZES[s]<SIZES[t] else 'trunc'
            return self.assign(f'{code} {LLVM[s]} {v} to {LLVM[t]}')
        if op=='register':
            if a[0]=='state':return self.f.state_base
            reg=self.f.m.contract['registers'][a[0]]
            if a[0]=='pc':return self.assign(f'call i64 asm sideeffect "mov $0, {reg}", "=r,~{{memory}}"()')
            if a[0]=='sp':
                value=self.assign(f'call i64 asm sideeffect "mov $0, {reg}", "=r,~{{memory}}"()')
            else:
                md=self.f.m.md('!{!"'+reg+'"}');value=self.assign(f'call i64 @llvm.read_register.i64(metadata {md})')
            return self.assign(f'inttoptr i64 {value} to ptr')
        if op=='vm':return self.load(self.f.gep(self.expr(self.g.top()),a[0]),V)
        if op=='address':return self.assign(f'getelementptr i8, ptr {self.expr(a[0])}, i64 {self.expr(a[1])}')
        if op=='load':return self.load(self.expr(a[0]),t)
        if op=='cmp':return self.assign(f'icmp {a[0]} {LLVM[a[1].type]} {self.expr(a[1])}, {self.expr(a[2])}')
        if op=='decode':
            kind=a[0];opcode,width={'u8':('ldrb',1),'u16':('ldrh',2),'u32':('ldr',4),'i32':('ldr',4)}[kind];self.decoders.append(kind)
            return self.assign(f'call i32 asm sideeffect "{opcode} ${{0:w}}, [x20], #{width}", "=r,~{{memory}}"()')
        if op in ('add','sub','and','or','xor','shl','lshr','mul'):return self.assign(f'{op} {LLVM[t]} {self.expr(a[0])}, {self.expr(a[1])}')
        raise ValueError('unlowered protocol expression '+op)
    def checkpoint(self,kind,instructions,bindings=()):
        f=self.f;label=f.m.symbol(f'qjs_bc_exit_{f.name}_{len(f.exits)}__');emitted=label+'${:uid}'
        directives=['.globl '+emitted,('.private_extern ' if f.m.apple else '.hidden ')+emitted]
        if f.m.apple:directives.append('.alt_entry '+emitted)
        directives.append(emitted+':')
        template='\\0A'.join(directives+instructions);args=', '.join('i64 '+v for _,v in bindings);constraints=','.join(['{'+r+'}' for r,_ in bindings]+['~{memory}'])
        f.out(f'call void asm sideeffect "{template}", "{constraints}"({args})');f.exits.append({'symbol':label,'kind':kind,'instructions':instructions,'bindings':[r for r,_ in bindings]})
    def lower(self):
        f=self.f
        f.lines.append(f'define hidden void @{f.name}(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) #0 !dbg {f.subprogram} {{')
        f.lines.append('entry:');f.root_cfi();
        from frames import state_pointer
        f.state_base=state_pointer(f)
        f.assign('%work','inttoptr i64 %entry_aux to ptr');f.out(f'br label %b{self.entry.id}')
        todo=[self.entry];seen=set()
        while todo:
            b=todo.pop(0)
            if b in seen:continue
            seen.add(b);f.lines.append(f'b{b.id}:')
            for i in b.instructions:
                f.locate(i.source);a=i.args
                if i.op in ('set','cell_store'):self.store(f.gep('%work',self.offsets[a[0]]),a[1].type,self.expr(a[1]))
                elif i.op=='result':
                    sig=SIG[a[1]];v='%entry_payload'
                    if sig.result==V:
                        v=self.assign('insertvalue {i64,i64} poison, i64 %entry_payload, 0');v=self.assign(f'insertvalue {{i64,i64}} {v}, i64 %entry_tag, 1')
                    elif sig.result==W:v=self.assign('trunc i64 %entry_payload to i32')
                    elif sig.result==P:v=self.assign('inttoptr i64 %entry_payload to ptr')
                    self.store(f.gep('%work',self.offsets[a[0]]),sig.result,v)
                elif i.op=='write':self.store(self.expr(a[0]),a[1].type,self.expr(a[1]))
                elif i.op=='putvm':self.store(f.gep(self.expr(self.g.top()),a[0]),V,self.expr(a[1]))
                elif i.op=='sp':
                    delta=a[0]
                    if isinstance(delta,int):self.checkpoint('protocol_sp',[f'{"add" if delta>0 else "sub"} x21, x21, #{abs(delta)}'])
                    else:self.checkpoint('protocol_sp',['mov x21, x10'],[('x10',self.expr(self.g.cast(delta,N)))])
                elif i.op=='pc':self.checkpoint('protocol_pc',['mov x20, x10'],[('x10',self.expr(a[0]))])
                elif i.op=='retain':
                    value=a[0];tag=self.expr(self.g.tag(value));payload=self.expr(self.g.bits(value));label=f.temp()[1:]
                    ref=self.assign(f'icmp slt i64 {tag}, 0');f.out(f'br i1 {ref}, label %{label}_retain, label %{label}_done');f.lines.append(label+'_retain:')
                    ptr=self.assign(f'inttoptr i64 {payload} to ptr');ptr=f.gep(ptr,-4);count=self.load(ptr,W);count=self.assign(f'add i32 {count}, 1');self.store(ptr,W,count);f.out('br label %'+label+'_done');f.lines.append(label+'_done:')
                elif i.op in ('consume','null_resource','external_result','external_cell'):pass
                else:raise ValueError('unlowered protocol statement '+i.op)
            t=b.terminator;a=t.args;f.locate(t.source)
            if t.op=='branch':f.out(f'br i1 {self.expr(a[0])}, label %b{a[1].id}, label %b{a[2].id}');todo+=list(a[1:])
            elif t.op=='jump':f.out(f'br label %b{a[0].id}');todo.append(a[0])
            elif t.op=='call':
                key,args,out,target=a;bindings=[];register=1
                for arg in args:
                    if arg.type==V:
                        value=self.expr(arg)
                        for lane in range(2):bindings.append(('x'+str(register),self.assign(f'extractvalue {{i64,i64}} {value}, {lane}')));register+=1
                    else:bindings.append(('x'+str(register),self.expr(self.g.cast(arg,N))));register+=1
                f.terminal('protocol_service',['b '+f.m.symbol(f'qjs_bc_protocol_call_{self.g.spec.name}_{b.id}')],bindings)
            else:
                instructions=[f'add sp, sp, #{self.size}']
                if t.op=='error':instructions+=['b '+f.m.symbol('qjs_bc_raise')]
                elif t.op=='finish':instructions+=['b '+f.m.symbol('qjs_bc_trace_'+self.g.spec.name)] if f.m.trace else ['ldrb w9, [x20], #1','ldr x9, [x22, w9, uxtw #3]','br x9']
                else:raise ValueError('invalid protocol terminal')
                f.terminal('dispatch' if t.op=='finish' else 'exception',instructions)
        f.lines.append('}')

def bridges(graph,export,symbol):
    text=[]
    for b in graph.calls:
        key,args,out,target=b.terminator.args;sig=SIG[key]
        text.append(export(f'qjs_bc_protocol_call_{graph.spec.name}_{b.id}'))
        text.append(publish_state(graph.offsets()[1],context=sig.context)+'    CALL_C '+sig.symbol+'\n    mov x2, sp\n    b '+symbol(phase_name(graph.spec,target))+'\n')
    return ''.join(text)
