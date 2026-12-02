"""Lower verified handler IR to native LLVM functions with explicit jump exits.

The LLVM module is compiled and linked as an object, including profile/debug/
unwind sections. No compiler assembly is parsed and no return is rewritten.
"""
import struct
from pathlib import Path
from ir import (Type,Pointer,TupleType,Value,JSValue,FrameRoot,InputEffect,I1,I8,I32,I64,F64,STATE_FIELDS,STATE_SCALARS,STATE_SLOTS,DECODER_COMPONENTS,c,verify)
from bridges import flow_tail
from reference_ir import NAMES as REFERENCE_NAMES


class LLVMModule:
    def __init__(self, contract, target, cached, trace=False, inline_calls=False):
        from frames import validate
        validate(contract)
        self.contract=contract
        self.c=contract['constants']
        self.target=target
        self.cached=cached and not trace
        self.trace=trace
        self.captured_fusion=False
        self.inline_calls=inline_calls and not trace
        self.apple='apple' in target or 'darwin' in target
        self.metadata=[]
        self.functions=[]
        self.manifest=[]
        self.source_map={}
        self.files={}
        self.debug_version=self.md('!{i32 2, !"Debug Info Version", i32 3}')
        self.dwarf_version=self.md('!{i32 2, !"Dwarf Version", i32 4}')
        file=self.debug_file(str(Path(__file__).with_name('operations.py')))
        self.unit=self.md('distinct !DICompileUnit(language: DW_LANG_C99, file: '+file+', producer: "QuickJS handler compiler", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)')
        empty=self.md('!{}')
        self.subroutine=self.md('!DISubroutineType(types: '+empty+')')

    def md(self, text):
        index=len(self.metadata)
        self.metadata.append(text)
        return f'!{index}'

    def debug_file(self,path):
        if path not in self.files:
            p=Path(path)
            self.files[path]=self.md('!DIFile(filename: "'+p.name+'", directory: "'+str(p.parent)+'")')
        return self.files[path]

    def symbol(self, name):
        return ('_' if self.apple else '')+name

    def add(self, program, inbound_cached):
        from native_invocation import NAMES,add
        if program.spec.family=='invocation' and program.spec.name in NAMES and self.inline_calls:
            return add(self,program,inbound_cached)
        if program.spec.family=='protocol':
            from protocol_backend import add
            return add(self,program,inbound_cached)
        from captured_branch import candidate
        if inbound_cached and self.captured_fusion and candidate(program.spec):
            from captured_backend import add
            return add(self,program)
        verify(program)
        function=Function(self,program,inbound_cached)
        self.functions.append(function.lower())
        self.manifest.append(function.manifest())
        self.source_map[function.name]=function.mapping()
        from keyed_ir import keyed
        if not inbound_cached and keyed(program.spec):
            from keyed_ir import describe,symbol
            for phase in ('hash','lookup','compare','probe'):
                continuation=Function(self,describe(program.spec,self.c,phase),False,entry_name=symbol(program.spec,phase))
                self.functions.append(continuation.lower());self.manifest.append(continuation.manifest())
                self.source_map[continuation.name]=continuation.mapping()
        if not inbound_cached and program.spec.name in ('put_field','put_array_el'):
            from transition_ir import describe,symbol
            for phase in ('result','fallback'):
                continuation=Function(self,describe(program.spec,self.c,phase),False,entry_name=symbol(program.spec,phase))
                self.functions.append(continuation.lower());self.manifest.append(continuation.manifest())
                self.source_map[continuation.name]=continuation.mapping()
        if program.spec.family=='field':
            from field_backend import add
            add(self,program.spec,inbound_cached)
        if not inbound_cached and program.spec.family=='numeric' and program.spec.name in REFERENCE_NAMES:
            from reference_ir import phases,describe_reference
            for phase in phases(program.spec):
                resume=Function(self,describe_reference(program.spec,phase),False)
                self.functions.append(resume.lower());self.manifest.append(resume.manifest())
                self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family=='local_numeric':
            from local_numeric import slow_graph
            from protocol_backend import add
            add(self,slow_graph(program.spec,self.c),False,aux_only=True)
        if not inbound_cached and program.spec.name=='get_array_el3':
            from dataclasses import replace
            from protocol_ops import describe_protocol
            from protocol_backend import add
            add(self,describe_protocol(replace(program.spec,family='protocol'),self.c),False,aux_only=True)
        if program.spec.family in ('flow','logical') and program.spec.service=='truthy':
            # Same semantics, two storage ABIs. A cached complex condition stays
            # in x0/x1 until an actual C/destructor boundary requires a spill.
            from control_flow import describe_control
            resume=Function(self,describe_control(program.spec,complex_entry=True),inbound_cached)
            self.functions.append(resume.lower())
            self.manifest.append(resume.manifest())
            self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family=='environment':
            from environment_ir import PHASES,describe_environment
            for phase in PHASES[program.spec.name]:
                resume=Function(self,describe_environment(program.spec,phase),False)
                self.functions.append(resume.lower())
                self.manifest.append(resume.manifest())
                self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family=='binding':
            from bindings_ir import phases,describe_binding
            for phase in phases(program.spec):
                resume=Function(self,describe_binding(program.spec,phase),False)
                self.functions.append(resume.lower())
                self.manifest.append(resume.manifest())
                self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family=='service_plan':
            from service_plans import PLANS,describe_plan
            if PLANS[program.spec.name].atom_slot is not None:
                from atom_ir import phases,describe_atom
                for phase in phases(PLANS[program.spec.name]):
                    resume=Function(self,describe_atom(program.spec,phase),False)
                    self.functions.append(resume.lower())
                    self.manifest.append(resume.manifest())
                    self.source_map[resume.name]=resume.mapping()
            for stage in range(1+len(PLANS[program.spec.name].release)):
                resume=Function(self,describe_plan(program.spec,True,stage),False)
                self.functions.append(resume.lower())
                self.manifest.append(resume.manifest())
                self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family in ('runtime','runtime_stack'):
            from runtime_ir import SERVICES,describe_runtime
            if SERVICES[program.spec.service].result!='error':
                resume=Function(self,describe_runtime(program.spec,True),False)
                self.functions.append(resume.lower())
                self.manifest.append(resume.manifest())
                self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family in ('flow','logical','predicate') and program.spec.service:
            from operations import describe
            continuation=describe(program.spec,self.c,self.length_atom,from_service=True)
            resume=Function(self,continuation,False)
            self.functions.append(resume.lower())
            self.manifest.append(resume.manifest())
            self.source_map[resume.name]=resume.mapping()
        if not inbound_cached and program.spec.family=='shuffle' and InputEffect.RELEASE in program.spec.input_effects:
            # Destruction is a C boundary. Its continuation is another audited
            # IR entry reading only surviving, materialized stack owners.
            resume=Function(self,program,False,resume=True)
            self.functions.append(resume.lower())
            self.manifest.append(resume.manifest())
            self.source_map[resume.name]=resume.mapping()

    def text(self):
        declarations=['declare void @llvm.sideeffect()', 'declare i64 @llvm.read_register.i64(metadata)', 'declare double @llvm.sqrt.f64(double)', 'declare i32 @llvm.fptosi.sat.i32.f64(double)']
        declarations += ['@'+name+' = external hidden constant ptr' for name in sorted(getattr(self,'data_addresses',set()))]
        declarations += [f'declare hidden void @{name}()' for name in sorted(getattr(self,'code_addresses',set()))]
        for op in ('add','sub','mul'):
            declarations.append(f'declare {{i32,i1}} @llvm.s{op}.with.overflow.i32(i32,i32)')
        features=','.join(f'+reserve-x{i}' for i in self.contract['handler_abi']['preserved'] if i not in (19,29,30))
        # Only the explicit threaded dispatch may branch indirectly. Some
        # instrumentation CFGs otherwise synthesize selector jump tables.
        attributes=f'attributes #0 = {{ nounwind noreturn noinline uwtable "frame-pointer"="none" "no-jump-tables"="true" "target-features"="{features}" }}'
        return ('target triple = "'+self.target+'"\n'+'\n'.join(declarations)+'\n'+
                '\n'.join(self.functions)+'\n'+attributes+'\n'+
                '!llvm.dbg.cu = !{'+self.unit+'}\n!llvm.module.flags = !{'+self.debug_version+', '+self.dwarf_version+'}\n'+
                '\n'.join(f'!{n} = {v}' for n,v in enumerate(self.metadata))+'\n')


class Function:
    def __init__(self,module,program,cached,resume=False,entry_name=None):
        self.m=module
        self.p=program
        self.spec=program.spec
        self.cached=cached
        self.materialize_selection=cached and FrameRoot('operand_selection').owner in program.borrow_roots
        self.resume=resume
        self.service_resume=program.entry_abi not in ('stack','keyed','transition','truthy_complex','fusion')
        self.output_cached=module.cached and (self.spec.family not in ('store','checked_store') or self.spec.keep)
        if self.spec.family in ('return','ret','clear_frame','runtime_stack','suspend','service_plan','invocation','binding','constructor_guard','throw','error'):self.output_cached=False
        if self.spec.family in ('local_numeric','reference','fusion'):self.output_cached=False
        if self.spec.family=='binding' and self.spec.pop:self.output_cached=False
        if self.spec.family=='invocation':self.output_cached=False
        if self.spec.family=='constructor_guard':self.output_cached=module.cached and cached
        if self.spec.family=='throw':self.output_cached=False
        if self.spec.family=='runtime_guard':self.output_cached=module.cached and cached
        if self.spec.family=='service_plan':
            from service_plans import PLANS
            self.output_cached=module.cached and PLANS[self.spec.name].result in ('value','bool')
        if self.spec.family=='shuffle':self.output_cached=module.cached and (self.spec.push>0 or cached and self.spec.pop==0)
        if self.spec.family=='flow':self.output_cached=module.cached and cached and self.spec.pop==0
        self.name=('qjs_bc_resume_'+('environment_' if self.spec.family=='environment' else 'binding_' if self.spec.family=='binding' else '')+program.phase+'_'+self.spec.name if program.phase else
                   'qjs_bc_resume_'+self.spec.name if resume else
                   'qjs_bc_resume_truthy_'+('cached_' if cached else '')+self.spec.name if program.entry_abi=='truthy_complex' else
                   'qjs_bc_resume_release'+str(program.release_stage)+'_'+self.spec.name if program.release_stage else
                   'qjs_bc_resume_service_'+self.spec.name if program.entry_abi.startswith('service_') else
                   'qjs_bc_resume_int_'+self.spec.name if self.service_resume else
                   'qjs_bc_cached_'+self.spec.name if cached else 'qjs_asm_handler_'+self.spec.name)
        if entry_name is not None:self.name=entry_name
        if self.spec.family=='native':
            from native_ir import symbol
            self.name=symbol(self.spec.service);self.output_cached=False
        if self.spec.family=='protocol':
            self.name=('qjs_bc_cached_' if cached else 'qjs_asm_handler_')+self.spec.name if program.phase=='entry' else 'qjs_bc_resume_protocol_'+program.phase+'_'+self.spec.name
        from frames import policy
        self.native_stack_bytes,self.state_source=policy(self.spec.service) if self.spec.family=='native' else (0,'current')
        self.state_base=None
        self.lines=[]
        self.serial=0
        self.exits=[]
        self.body_sources=[]
        self.operand_snapshots={}
        self.register_bases={}
        self.location=None
        self.locations={}
        first=program.entry.instructions[0].source if program.entry.instructions else program.entry.terminator.source
        self.source_file=first[0]
        self.source_line=first[1]
        file=module.debug_file(self.source_file)
        self.subprogram=module.md('distinct !DISubprogram(name: "'+self.name+'", linkageName: "'+self.name+'", scope: '+file+', file: '+file+', line: '+str(self.source_line)+', type: '+module.subroutine+', scopeLine: '+str(self.source_line)+', spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: '+module.unit+')')
        self.end_labels={b:self.block(b) for b in program.blocks}
        for b in program.blocks:
            for i in b.instructions:
                if i.op in ('key_hash','key_lookup','key_compare'):self.end_labels[b]=f'{i.op}_{i.result.id}_done'
                if i.op=='retain' and hasattr(i,'result'):
                    self.end_labels[b]=f'retain_done_{i.result.id}'
                if i.op in ('native_decref','native_retain'):self.end_labels[b]=f'native_rc_done_{i.result.id}'
                if i.op in ('call_is_bytecode','call_class'):self.end_labels[b]=f'call_guard_done_{i.result.id}'
        self.sp_md=self.m.md('!{!"'+module.contract['registers']['sp']+'"}')

    def layout_offset(self,reference):
        if isinstance(reference,tuple):return sum(self.layout_offset(part) for part in reference)
        return self.m.c[reference] if isinstance(reference,str) else reference

    def snapshot_memory_bases(self):
        # Each entry is a no-C, fixed-native-SP region. Read SP once in its
        # dominating entry block; LLVM can fold ordinary GEP/loads into SP.
        registers=set();state=False
        for block in self.p.blocks:
            for i in block.instructions:
                if (i.op in ('state_field','state_scalar','state_slot') or
                    i.op=='frame_slot' and i.attrs['bank']=='var_refs' or
                    i.op=='native_register' and i.attrs['bank']=='state'):state=True
                if i.op in ('current_opcode','fusion_pc'):registers.add('x20')
                if i.op=='realm_string_prototype':registers.add(self.m.contract['registers']['context'])
                if i.op=='frame_feedback':registers.add(self.m.contract['registers']['constants'])
        if state:
            from frames import state_pointer
            if self.spec.family=='native' and self.spec.service.startswith('frame_inline_call'):
                # Preserve the parent across an in-function SP switch. A
                # read_register SP expression may otherwise be rematerialized.
                bits=self.assign(self.temp(),'call i64 asm "mov $0, sp", "=r"()')
                self.state_base=self.assign(self.temp(),f'inttoptr i64 {bits} to ptr')
            else:self.state_base=state_pointer(self)
            self.register_bases['sp']=self.state_base
        for reg in sorted(registers):
            md=self.m.md('!{!"'+reg+'"}')
            bits=self.assign(self.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
            self.register_bases[reg]=self.assign(self.temp(),f'inttoptr i64 {bits} to ptr')

    def load_state(self,lhs,llvm_type,offset):
        pointer=self.gep(self.state_base,offset)
        return self.assign(lhs,f'load {llvm_type}, ptr {pointer}, align {4 if llvm_type=="i32" else 8}')

    def block(self,b):
        return f'b{b.id}_{b.name}'

    def out(self,line):
        self.lines.append('    '+line+(', !dbg '+self.location if self.location else ''))

    def locate(self,source):
        if source not in self.locations:
            self.locations[source]=self.m.md('!DILocation(line: '+str(source[1])+', column: 1, scope: '+self.subprogram+')')
        self.location=self.locations[source]

    def temp(self):
        self.serial+=1
        return f'%lowered{self.serial}'

    def v(self,v):
        if not v.constant:
            return f'%v{v.id}'
        if isinstance(v.type,Pointer):
            return 'null'
        if v.type==I1:
            return 'true' if v.literal else 'false'
        if v.type==F64:
            return '0x'+struct.pack('>d',float(v.literal)).hex().upper()
        return str(int(v.literal))

    def typed(self,v):
        return v.type.value+' '+self.v(v)

    def assign(self,lhs,expression):
        self.out(f'{lhs} = {expression}')
        return lhs

    def gep(self,base,offset):
        return self.assign(self.temp(),f'getelementptr i8, ptr {base}, i64 {offset}')

    def read(self,operand,kind,lhs=None):
        lhs=lhs or self.temp()
        if self.cached and operand.slot==0:
            if kind=='tag':
                value='%entry_tag'
            elif kind=='bits':
                value='%entry_payload'
            else:
                expression=('bitcast i64 %entry_payload to double' if kind=='float' else 'trunc i64 %entry_payload to i32')
                return self.assign(lhs,expression)
            return value
        if operand.slot in self.operand_snapshots:
            payload,tag=self.operand_snapshots[operand.slot]
            if kind in ('bits','tag'):return payload if kind=='bits' else tag
            expression=f'bitcast i64 {payload} to double' if kind=='float' else f'trunc i64 {payload} to i32'
            return self.assign(lhs,expression)
        offset=-(operand.slot+1)*self.m.c['JS_ASM_VALUE_SIZE']
        if kind=='tag':
            offset+=self.m.c['JS_ASM_VALUE_TAG']
        ptr=self.gep('%vmsp',offset)
        ty='double' if kind=='float' else 'i32' if kind in ('int','small_int') else 'i64'
        return self.assign(lhs,f'load {ty}, ptr {ptr}, align {4 if ty=="i32" else 8}')

    def asm(self,instructions,inputs=(),constraints=()):
        template='\\0A'.join(instructions).replace('"','\\22')
        operands=', '.join(self.typed(v) for v in inputs)
        constraints=','.join([*constraints,'~{memory}'])
        self.out(f'call void asm sideeffect "{template}", "{constraints}"({operands})')

    def root_cfi(self):
        # Root entry saves the C caller's registers once. Generated handlers
        # share that frame even when the native SP points at a child JS frame.
        frame=self.m.contract['handler_abi']['root_frame']
        rules=[f'.cfi_def_cfa x{frame["cfa_register"]}, {frame["size"]}']
        rules += [f'.cfi_offset {reg}, {offset}' for reg,offset in frame['saved_registers'].items()]
        self.asm(rules)

    def lower(self):
        from native_backend import signature
        args=signature() if self.spec.family=='native' else 'i64 %entry_payload, i64 %entry_tag, i64 %entry_aux'
        self.lines.append(f'define hidden void @{self.name}({args}) #0 !dbg {self.subprogram} {{')
        for b in self.p.blocks:
            self.current_native_block=b;self.current_native_predecessor=self.block(b)
            self.lines.append(self.block(b)+':')
            if b==self.p.entry:
                self.root_cfi()
                self.snapshot_memory_bases()
                if self.spec.family=='native':
                    self.native_banks={}
                    for bank in dict.fromkeys(i.attrs['bank'] for block in self.p.blocks for i in block.instructions if i.op=='native_register'):
                        if sum(i.op=='native_register' and i.attrs['bank']==bank for block in self.p.blocks for i in block.instructions)<2:continue
                        if bank in ('state','native_sp'):continue
                        reg=self.m.contract['registers'][bank]
                        self.native_banks[bank]=self.assign(self.temp(),f'call i64 asm "mov $0, {reg}", "=r"()')
                self.assign('%sp_bits',f'call i64 @llvm.read_register.i64(metadata {self.sp_md})')
                self.assign('%vmsp','inttoptr i64 %sp_bits to ptr')
                if self.materialize_selection:
                    # Dynamic stack selection can name slot zero. Publish its
                    # cached owner before any selected payload/tag is loaded,
                    # rather than waiting until the eventual C boundary.
                    self.store_value('%vmsp',-self.m.c['JS_ASM_VALUE_SIZE'],'%entry_payload','%entry_tag')
                from service_plans import PLANS
                snapshot_heap=self.spec.family=='service_plan' and bool(PLANS[self.spec.name].fast_store) and self.p.entry_abi=='stack'
                snapshot_feedback=self.spec.family=='field' and any(i.op=='frame_feedback' for block in self.p.blocks for i in block.instructions)
                if not self.cached and (self.spec.family in ('flow','logical') or snapshot_feedback) or snapshot_heap:
                    # A no-call IR region owns an immutable operand snapshot.
                    # PC-decoder inline asm clobbers LLVM memory knowledge;
                    # later releases must use the same classified owner.
                    for operand in self.p.inputs:
                        payload=self.read(operand,'bits');tag=self.read(operand,'tag')
                        self.operand_snapshots[operand.slot]=(payload,tag)
                if self.spec.family=='shuffle':
                    # VM owners are immutable within this no-call region.
                    # Retain-counter stores cannot invalidate/reload their
                    # payload/tag snapshots. Destruction leaves this region.
                    for slot in self.shuffle_read_slots():
                        operand=self.p.inputs[slot]
                        payload=self.read(operand,'bits');tag=self.read(operand,'tag')
                        self.operand_snapshots[slot]=(payload,tag)
                if self.spec.family=='reference':
                    for operand in self.p.inputs:
                        if operand.slot in self.p.consumed_slots:continue
                        self.operand_snapshots[operand.slot]=(self.read(operand,'bits'),self.read(operand,'tag'))
                if self.cached and self.spec.family=='invocation':
                    self.store_value('%vmsp',-self.m.c['JS_ASM_VALUE_SIZE'],'%entry_payload','%entry_tag')
                if self.cached and self.spec.pop==0 and self.spec.family not in ('shuffle','flow','constructor_guard'):
                    # A producer preserves the previous cached owner in its
                    # reserved stack cell before installing a new top value.
                    self.store_value('%vmsp',-self.m.c['JS_ASM_VALUE_SIZE'],'%entry_payload','%entry_tag')
            for i in b.instructions:
                self.locate(i.source)
                self.instruction(i)
            self.locate(b.terminator.source)
            self.terminator(b.terminator)
        self.lines.append('}')
        return '\n'.join(self.lines)

    def instruction(self,i):
        op,args,lhs=i.op,i.args,f'%v{i.result.id}'
        self.body_sources.append({'value':i.result.id,'operation':op,'source':i.source})
        if op in ('key_hash','key_lookup','key_compare'):
            from keyed_backend import instruction
            instruction(self,i,lhs);return
        if op=='runtime_megacache':
            reg=self.m.contract['registers']['runtime'];md=self.m.md('!{!"'+reg+'"}')
            bits=self.assign(self.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
            root=self.assign(self.temp(),f'inttoptr i64 {bits} to ptr');self.register_bases[reg]=root
            pointer=self.gep(root,self.m.c['JS_ASM_RT_IC_MEGA'])
            self.assign(lhs,f'load ptr, ptr {pointer}, align 8');return
        if op=='frame_feedback':
            pointer=self.gep(self.register_bases[self.m.contract['registers']['constants']],self.m.c['JS_ASM_CPOOL_FEEDBACK'])
            self.assign(lhs,f'load ptr, ptr {pointer}, align 8');return
        if op in ('normalized_atom','lookup_hash','lookup_candidate'):
            self.assign(lhs,'trunc i64 %entry_aux to i32');return
        if op in ('transition_result','transition_slot','transition_atom'):
            from transition_ir import instruction
            instruction(self,i,lhs);return
        if op=='feedback_snapshot':
            # The entry consumed this u32 once. Reload it after normalization
            # so it need not occupy a GPR throughout the string lookup loops.
            md=self.m.md('!{!"x20"}')
            bits=self.assign(self.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
            base=self.assign(self.temp(),f'inttoptr i64 {bits} to ptr');self.register_bases['x20']=base
            pointer=self.gep(base,-4);self.assign(lhs,f'load i32, ptr {pointer}, align 1');return
        if op=='feedback_index':
            self.asm_u32(lhs,address=True);return
        if op=='array_property_slot':
            pointer=self.gep(self.v(args[0]),self.m.c['JS_ASM_OBJECT_PROP'])
            values=self.assign(self.temp(),f'load ptr, ptr {pointer}, align 8')
            offset=self.assign(self.temp(),f'mul i64 {self.v(args[2])}, 16')
            self.assign(lhs,f'getelementptr i8, ptr {values}, i64 {offset}');return
        if op=='ic_property_slot':
            values=self.gep(self.v(args[0]),self.m.c['JS_ASM_OBJECT_PROP'])
            values=self.assign(self.temp(),f'load ptr, ptr {values}, align 8')
            index=self.gep(self.v(args[1]),self.m.c['JS_ASM_IC_INDEX'])
            index=self.assign(self.temp(),f'load i32, ptr {index}, align 4')
            index=self.assign(self.temp(),f'zext i32 {index} to i64')
            offset=self.assign(self.temp(),f'mul i64 {index}, 16')
            self.assign(lhs,f'getelementptr i8, ptr {values}, i64 {offset}');return
        a=self.v(args[0]) if args and isinstance(args[0],Value) else None
        if op in ('fusion_pc','fusion_peek'):
            from captured_backend import instruction
            instruction(self,i,lhs)
        elif op.startswith('native_'):
            from native_backend import instruction
            instruction(self,i,lhs)
            if op in ('native_decref','native_retain'):self.current_native_predecessor=f'native_rc_done_{i.result.id}'
        elif op in ('heap_replace','array_length_store','array_count_store','typed_store'):
            from heap_backend import instruction
            instruction(self,i,lhs)
        elif op in ('atom_result','atom_nonzero','atom_aux'):
            from atom_backend import instruction
            instruction(self,i,lhs)
        elif op in ('state_slot','environment_pointer'):
            from environment_backend import instruction
            instruction(self,i,lhs)
        elif op in ('binding_index','binding_slot','binding_flags'):
            from bindings_backend import instruction
            instruction(self,i,lhs)
        elif op in ('call_argv','call_is_bytecode','call_class','call_entry'):
            from invocation_backend import instruction
            instruction(self,i,lhs)
        elif op=='operand':
            value=self.read(args[0],i.attrs['kind'],lhs)
            if value!=lhs:self.assign(lhs,f'add {i.result.type.value} {value}, 0')
        elif op=='operand_pointer':
            bits=self.read(args[0],'bits')
            self.assign(lhs,f'inttoptr i64 {bits} to ptr')
        elif op=='tag_in':
            tag=self.read(args[0],'tag')
            comparisons=[]
            for n in sorted(i.attrs['tags']):
                comparisons.append(self.assign(self.temp(),f'icmp eq i64 {tag}, {n}'))
            if not comparisons:
                self.assign(lhs,'or i1 false, false')
            else:
                result=comparisons[0]
                for cmp in comparisons[1:]:
                    result=self.assign(self.temp(),f'or i1 {result}, {cmp}')
                self.assign(lhs,f'or i1 {result}, false')
        elif op=='reference_result':
            self.assign(lhs,f'trunc i64 %entry_payload to {i.result.type.value}')
        elif op=='runtime_result':
            self.assign(lhs,'trunc i64 %entry_payload to i32')
        elif op=='runtime_lane':
            self.assign(lhs,'add i64 '+('%entry_payload' if i.attrs['lane']==0 else '%entry_tag')+', 0')
        elif op=='runtime_ok':
            self.assign(lhs,'icmp ne i64 %entry_tag, 6')
        elif op=='vm_top':
            self.assign(lhs,'getelementptr i8, ptr %vmsp, i64 0')
        elif op=='current_opcode':
            pointer=self.gep(self.register_bases['x20'],-1)
            byte=self.assign(self.temp(),f'load i8, ptr {pointer}, align 1')
            self.assign(lhs,f'zext i8 {byte} to i32')
        elif op=='state_scalar':
            offset=self.layout_offset(STATE_SCALARS[i.attrs['field']][1])
            self.load_state(lhs,i.result.type.value,offset)
        elif op=='named_atom':
            self.assign(lhs,f'add i32 {self.m.atoms[i.attrs["name"]]}, 0')
        elif op=='typed_array_length_code':
            if not hasattr(self.m,'data_addresses'):self.m.data_addresses=set()
            name='js_asm_typed_array_length_code';self.m.data_addresses.add(name)
            code=self.assign(self.temp(),f'load ptr, ptr @{name}, align 8')
            self.assign(lhs,f'ptrtoint ptr {code} to i64')
        elif op=='field_atom':
            self.assign(lhs,'trunc i64 %entry_aux to i32')
        elif op=='state_field':
            offset=self.m.c[STATE_FIELDS[i.attrs['field']][1]]
            self.load_state(lhs,'ptr',offset)
        elif op=='realm_string_prototype':
            realm=self.register_bases[self.m.contract['registers']['context']]
            table=self.assign(self.temp(),f'load ptr, ptr {self.gep(realm,self.m.c["JS_ASM_CTX_CLASS_PROTO"])}, align 8')
            self.assign(lhs,f'getelementptr i8, ptr {table}, i64 {self.m.c["JS_ASM_CLASS_STRING"]*self.m.c["JS_ASM_VALUE_SIZE"]}')
        elif op=='label_position':
            self.assign(lhs,'call {i32,i64} asm sideeffect "ldr ${0:w}, [x20], #4\\0Amov $1, x20", "=r,=r,~{memory}"()')
        elif op=='branch_offset':
            opcode={'i8':'ldrsb','i16':'ldrsh','i32':'ldrsw'}[i.attrs['kind']]
            self.assign(lhs,f'call i64 asm sideeffect "{opcode} $0, [x20]", "=r,~{{memory}}"()')
        elif op=='decode':
            instructions={'u8':('ldrb',1),'u16':('ldrh',2),'u32':('ldr',4),
                          'i8':('ldrsb',1),'i16':('ldrsh',2),'i32':('ldr',4)}
            kind=i.attrs['kind']
            if kind in DECODER_COMPONENTS:
                parts=[instructions[part] for part in DECODER_COMPONENTS[kind]]
                text='\\0A'.join(f'{op} ${{{n}:w}}, [x20], #{width}' for n,(op,width) in enumerate(parts))
                constraints=','.join(['=r']*len(parts)+['~{memory}'])
                self.assign(lhs,f'call {i.result.type.value} asm sideeffect "{text}", "{constraints}"()')
            else:
                opcode,width=instructions[kind]
                self.assign(lhs,f'call i32 asm sideeffect "{opcode} ${{0:w}}, [x20], #{width}", "=r,~{{memory}}"()')
        elif op=='frame_slot':
            bank=i.attrs['bank']
            register=None if bank=='var_refs' else self.m.contract['registers'][bank]
            if bank=='var_refs':
                offset=self.m.c['JS_ASM_STATE_VAR_REFS']
                base=self.load_state(self.temp(),'ptr',offset)
            else:
                md=self.m.md('!{!"'+register+'"}')
                bits=self.assign(self.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
                base=self.assign(self.temp(),f'inttoptr i64 {bits} to ptr')
            scale=8 if bank=='var_refs' else self.m.c['JS_ASM_VALUE_SIZE']
            index=self.assign(self.temp(),f'mul i64 {a}, {scale}')
            if bank=='var_refs':
                refslot=self.assign(self.temp(),f'getelementptr i8, ptr {base}, i64 {index}')
                ref=self.assign(self.temp(),f'load ptr, ptr {refslot}, align 8')
                valueptr=self.gep(ref,self.m.c['JS_ASM_VAR_REF_PVALUE'])
                self.assign(lhs,f'load ptr, ptr {valueptr}, align 8')
            else:
                self.assign(lhs,f'getelementptr i8, ptr {base}, i64 {index}')
        elif op=='atom':
            if self.spec.length:
                self.assign(lhs,f'add i32 {self.m.length_atom}, 0')
            else:
                self.asm_u32(lhs)
        elif op=='phi':
            incoming=', '.join(f'[ {self.v(v)}, %{self.end_labels[p]} ]' for v,p in i.attrs['incoming'])
            self.assign(lhs,f'phi {i.result.type.value} {incoming}')
        elif op in ('add','sub','mul','and','or','xor','shl','ashr','lshr','sdiv','srem','fadd','fsub','fmul','fdiv'):
            self.assign(lhs,f'{op} {args[0].type.value} {a}, {self.v(args[1])}')
        elif op=='compare':
            self.assign(lhs,f'{"fcmp" if args[0].type==F64 else "icmp"} {i.attrs["predicate"]} {args[0].type.value} {a}, {self.v(args[1])}')
        elif op in ('zext','sext','trunc','sitofp','uitofp','fpext','fptrunc','bitcast','inttoptr','ptrtoint'):
            self.assign(lhs,f'{op} {self.typed(args[0])} to {i.result.type.value}')
        elif op in ('fsqrt','fptosi_sat'):
            intrinsic = 'double @llvm.sqrt.f64' if op=='fsqrt' else 'i32 @llvm.fptosi.sat.i32.f64'
            self.assign(lhs,f'call {intrinsic}({self.typed(args[0])})')
        elif op=='fneg':
            self.assign(lhs,f'fneg double {a}')
        elif op=='select':
            self.assign(lhs,f'select {self.typed(args[0])}, {self.typed(args[1])}, {self.typed(args[2])}')
        elif op=='checked':
            self.assign(lhs,f'call {{i32,i1}} @llvm.s{i.attrs["instruction"]}.with.overflow.i32({self.typed(args[0])}, {self.typed(args[1])})')
        elif op=='extract':
            self.assign(lhs,f'extractvalue {self.typed(args[0])}, {i.attrs["index"]}')
        elif op=='address':
            index=self.v(args[1])
            if i.attrs['scale']!=1:
                index=self.assign(self.temp(),f'mul i64 {index}, {i.attrs["scale"]}')
            if i.attrs['offset']:
                index=self.assign(self.temp(),f'add i64 {index}, {i.attrs["offset"]}')
            self.assign(lhs,f'getelementptr i8, ptr {a}, i64 {index}')
        elif op=='field':
            field=self.p.fields[i.attrs['field']]
            offset=self.m.c[field.offset] if isinstance(field.offset,str) else field.offset
            pointer=self.gep(a,offset)
            self.assign(lhs,f'load {i.result.type.value}, ptr {pointer}, align 1')
        elif op in ('load','load_payload','load_tag'):
            pointer=self.gep(a,self.m.c['JS_ASM_VALUE_TAG']) if op=='load_tag' else a
            self.assign(lhs,f'load {i.result.type.value}, ptr {pointer}, align 1')
        elif op=='retain':
            js=args[0]
            payload,tag=self.v(js.payload),self.v(js.tag)
            ref=self.assign(self.temp(),f'icmp slt i64 {tag}, 0')
            self.out(f'br i1 {ref}, label %retain_ref_{i.result.id}, label %retain_done_{i.result.id}')
            self.lines.append(f'retain_ref_{i.result.id}:')
            pointer=self.assign(self.temp(),f'inttoptr i64 {payload} to ptr')
            counter=self.gep(pointer,self.m.c['JS_ASM_REFCOUNT'])
            old=self.assign(self.temp(),f'load i32, ptr {counter}, align 1')
            new=self.assign(self.temp(),f'add i32 {old}, 1')
            self.out(f'store i32 {new}, ptr {counter}, align 1')
            self.out(f'br label %retain_done_{i.result.id}')
            self.lines.append(f'retain_done_{i.result.id}:')
            self.assign(lhs,'or i1 true, false')
        else:
            raise ValueError('unlowered instruction '+op)

    def decoder_parts(self):
        if self.p.entry_abi!='stack' or self.spec.family=='fusion':return []
        from operations import has_feedback
        parts=DECODER_COMPONENTS.get(self.spec.decoder,())
        if has_feedback(self.spec.name):
            parts=(('u32',) if self.spec.name in ('get_field','get_field2','put_field') else ())+('u32',)
        return [(('ldr' if part in ('u32','i32') else 'ldrb' if part=='u8' else 'ldrh'),
                 {'u32':4,'i32':4,'u8':1,'u16':2}[part]) for part in parts]

    def asm_u32(self,lhs,address=False):
        # Explicit PC operand decoder. It advances once, before any semantic
        # branch, and has no C ABI clobber or function-call overhead.
        if not address:
            # Scalar atoms stay in the original GPR32 class. Widening these
            # outputs can force a receiver-tag save before the common hit.
            self.assign(lhs,'call i32 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"()')
            return
        # LDR W defines the entire X register with zero upper bits. Expose that
        # fact before truncating to the typed i32 operand; an i32 asm output
        # alone makes LLVM insert a zero-extension move for later addressing.
        unsigned=self.m.md('!{i64 0, i64 4294967296}')
        wide=self.assign(self.temp(),'call i64 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"(), !range '+unsigned)
        self.assign(lhs,f'trunc i64 {wide} to i32')

    def parts(self,result):
        if isinstance(result,JSValue):
            return result.payload,result.tag
        if result.type==F64:
            bits=self.assign(self.temp(),f'bitcast double {self.v(result)} to i64')
            return bits,8
        bits=self.assign(self.temp(),f'zext {self.typed(result)} to i64')
        return bits,1 if result.type==I1 else 0

    def pack(self,result):
        payload,tag=self.parts(result)
        return (self.v(payload) if isinstance(payload,Value) else payload,
                self.v(tag) if isinstance(tag,Value) else str(tag))

    def terminal(self,kind,instructions,bindings=(),stack_commit=None):
        label=self.m.symbol(f'qjs_bc_exit_{self.name}_{len(self.exits)}__')
        emitted_label=label+'${:uid}'
        directives=[f'.globl {emitted_label}',f'.private_extern {emitted_label}' if self.m.apple else f'.hidden {emitted_label}']
        if self.m.apple:
            directives.append(f'.alt_entry {emitted_label}')
        directives.append(emitted_label+':')
        # Bind result/scratch registers explicitly; function return conventions
        # are irrelevant because every generated exit is a jump, never a ret.
        args=', '.join('i64 '+v for _,v in bindings)
        constraints=','.join(['{'+reg+'}' for reg,_ in bindings]+['~{memory}'])
        template='\\0A'.join(directives+instructions)
        self.out(f'call void asm sideeffect "{template}", "{constraints}"({args})')
        self.out('unreachable')
        exit={'symbol':label,'kind':kind,'instructions':instructions,'bindings':[r for r,_ in bindings]}
        if stack_commit is not None:exit['stack_commit']=stack_commit
        self.exits.append(exit)

    def next(self,result,pc_target=None):
        size=self.m.c['JS_ASM_VALUE_SIZE']
        delta=size*(self.spec.physical_push-self.spec.pop)
        bindings=[]
        if self.output_cached:
            payload,tag=self.pack(result)
            bindings=[('x0',payload),('x1',tag)]
            if self.cached and self.spec.pop and self.spec.input_effects[0]==InputEffect.KEEP:
                self.store_value('%vmsp',-size,'%entry_payload','%entry_tag')
        else:
            if delta==size:
                # The store and VM-SP update cross the LLVM/assembly boundary
                # together. LLVM cannot fold a store into an opaque dispatch's
                # add to the reserved x21 register. Zero constants need no GPR.
                registers=[]
                for register,value in zip(('x0','x1'),self.pack(result)):
                    registers.append('xzr' if value=='0' else register)
                    if value!='0':bindings.append((register,value))
                self.dispatch(delta,bindings,registers,pc_target)
                return
            # Plain mode may store FP results directly, without a forced GPR
            # round trip through x0/x1.
            offset=delta-size
            if isinstance(result,Value) and result.type==F64:
                pointer=self.gep('%vmsp',offset)
                self.out(f'store double {self.v(result)}, ptr {pointer}, align 8')
                tagptr=self.gep('%vmsp',offset+self.m.c['JS_ASM_VALUE_TAG'])
                self.out(f'store i64 {self.m.c["JS_ASM_TAG_FLOAT64"]}, ptr {tagptr}, align 8')
            else:
                self.store_value('%vmsp',offset,*self.pack(result))
        self.dispatch(delta,bindings,pc_target=pc_target)

    def dispatch(self,delta,bindings=(),stack_write=None,pc_target=None):
        instructions=[]
        commit=None
        if stack_write is not None:
            size=self.m.c['JS_ASM_VALUE_SIZE']
            if self.output_cached or delta!=size:
                raise ValueError('post-index commit requires a plain stack push')
            payload,tag=stack_write
            instructions.append(f'stp {payload}, {tag}, [x21], #{size}')
            commit={'offset':0,'bytes':size,'sp_delta':delta,'registers':stack_write}
        elif delta:
            instructions.append(f'{"add" if delta>0 else "sub"} x21, x21, #{abs(delta)}')
        if pc_target is not None:
            bindings=[*bindings,('x10',self.v(pc_target))]
            instructions.append('mov x20, x10')
        if self.m.trace:
            target=self.m.symbol('qjs_bc_trace_'+self.spec.name)
            instructions.append('b '+target)
        else:
            opcode='w9' if self.m.cached else 'w23'
            table='x23' if self.output_cached else 'x22'
            instructions += [f'ldrb {opcode}, [x20], #1',f'ldr x9, [{table}, {opcode}, uxtw #3]','br x9']
        self.terminal('dispatch',instructions,bindings,commit)

    def store_value(self,base,offset,payload,tag):
        p=self.gep(base,offset)
        t=self.gep(base,offset+self.m.c['JS_ASM_VALUE_TAG'])
        self.out(f'store i64 {payload}, ptr {p}, align 8')
        self.out(f'store i64 {tag}, ptr {t}, align 8')

    def write_frame(self,pointer,value):
        payload,tag=self.pack(value)
        old=self.assign(self.temp(),f'load i64, ptr {self.v(pointer)}, align 8')
        tagptr=self.gep(self.v(pointer),self.m.c['JS_ASM_VALUE_TAG'])
        oldtag=self.assign(self.temp(),f'load i64, ptr {tagptr}, align 8')
        if self.spec.family=='clear_frame':
            # A VM value is two scalar words. Keep this fixed sentinel store
            # paired rather than synthesizing a SIMD literal-pool load.
            self.out(f'call void asm sideeffect "stp $1, $2, [$0]", "r,r,r,~{{memory}}"(ptr {self.v(pointer)}, i64 {payload}, i64 {tag})')
        else:self.store_value(self.v(pointer),0,payload,tag)
        ref=self.assign(self.temp(),f'icmp slt i64 {oldtag}, 0')
        self.out(f'br i1 {ref}, label %release_slot, label %commit_slot')
        self.lines.append('release_slot:')
        oldptr=self.assign(self.temp(),f'inttoptr i64 {old} to ptr')
        counter=self.gep(oldptr,self.m.c['JS_ASM_REFCOUNT'])
        count=self.assign(self.temp(),f'load i32, ptr {counter}, align 1')
        decremented=self.assign(self.temp(),f'sub i32 {count}, 1')
        self.out(f'store i32 {decremented}, ptr {counter}, align 1')
        dead=self.assign(self.temp(),f'icmp sle i32 {decremented}, 0')
        self.out(f'br i1 {dead}, label %destroy_slot, label %commit_slot')
        self.lines.append('destroy_slot:')
        if self.cached:
            self.store_value('%vmsp',-self.m.c['JS_ASM_VALUE_SIZE'],'%entry_payload','%entry_tag')
        bindings=[('x4',old),('x5',oldtag)]
        if self.output_cached:bindings=[('x0',payload),('x1',tag),*bindings]
        self.terminal('destroy',['b '+self.m.symbol(f'qjs_bc_destroy_{"cached" if self.cached else "plain"}_{self.spec.name}')],bindings)
        self.lines.append('commit_slot:')
        self.dispatch(self.m.c['JS_ASM_VALUE_SIZE']*(self.spec.push-self.spec.pop),
                      [('x0',payload),('x1',tag)] if self.output_cached else [])

    def shuffle_read_slots(self):
        slots=set(self.spec.stack_map)
        if not self.resume:slots |= {i for i,e in enumerate(self.spec.input_effects) if e==InputEffect.RELEASE}
        return sorted(slots)

    def shuffle_write_indices(self):
        # Outputs occupy disjoint cells, so an output which stays in its
        # original materialized cell needs no store. Cached slot zero has no
        # such guarantee: its reserved memory cell may contain stale data.
        count=self.spec.push-int(self.output_cached and self.spec.push>0)
        return [i for i in range(count) if i-self.spec.pop!=-(self.spec.stack_map[i]+1)
                or self.cached and self.spec.stack_map[i]==0]

    def stack_commit(self,values):
        size=self.m.c['JS_ASM_VALUE_SIZE']
        removed=[v for v,e in zip(self.p.inputs,self.spec.input_effects) if e==InputEffect.RELEASE]
        if len(removed)>1:raise ValueError('stack permutation permits at most one removed owner')
        if removed and not self.resume:
            payload=self.read(removed[0],'bits');tag=self.read(removed[0],'tag')
            ref=self.assign(self.temp(),f'icmp slt i64 {tag}, 0')
            self.out('br i1 '+ref+', label %release_removed, label %shuffle_ready')
            self.lines.append('release_removed:')
            ptr=self.assign(self.temp(),f'inttoptr i64 {payload} to ptr')
            counter=self.gep(ptr,self.m.c['JS_ASM_REFCOUNT'])
            old=self.assign(self.temp(),f'load i32, ptr {counter}, align 1')
            new=self.assign(self.temp(),f'sub i32 {old}, 1')
            self.out(f'store i32 {new}, ptr {counter}, align 1')
            dead=self.assign(self.temp(),f'icmp sle i32 {new}, 0')
            self.out('br i1 '+dead+', label %destroy_removed, label %shuffle_ready')
            self.lines.append('destroy_removed:')
            bindings=[('x4',payload),('x5',tag)]
            if self.cached:bindings += [('x0','%entry_payload'),('x1','%entry_tag')]
            self.terminal('destroy',['b '+self.m.symbol(f'qjs_bc_destroy_{"cached" if self.cached else "plain"}_{self.spec.name}')],bindings)
            self.lines.append('shuffle_ready:')
        bindings=[];commit=None
        delta=(self.spec.push-self.spec.pop)*size
        writes=set(self.shuffle_write_indices())
        for i,value in enumerate(values):
            payload,tag=self.pack(value)
            if self.output_cached and i==len(values)-1:
                bindings=[('x0',payload),('x1',tag)]
            elif i in writes:
                if not self.output_cached and delta==size and i==len(values)-1:
                    commit=[]
                    for register,lane in zip(('x0','x1'),(payload,tag)):
                        commit.append('xzr' if lane=='0' else register)
                        if lane!='0':bindings.append((register,lane))
                else:self.store_value('%vmsp',(i-self.spec.pop)*size,payload,tag)
        if self.cached and self.spec.pop==0:
            bindings=[('x0','%entry_payload'),('x1','%entry_tag')]
        self.dispatch(delta,bindings,commit)

    def interrupt_tick(self,context):
        # Context creation and __js_poll_interrupts initialize/reset this
        # counter. Every expired tick polls before another tick, so signed
        # underflow is unreachable. This value fact is not profile metadata.
        ptr=self.gep(context,self.m.c['JS_ASM_CTX_INTERRUPT'])
        old=self.assign(self.temp(),f'load i32, ptr {ptr}, align 4')
        new=self.assign(self.temp(),f'sub nsw i32 {old}, 1');self.out(f'store i32 {new}, ptr {ptr}, align 4')
        return self.assign(self.temp(),f'icmp sgt i32 {new}, 0')

    def flow(self,displacement,branch_spec=None,release_condition=True):
        region='flow_'+str(self.serial);self.serial+=1
        if release_condition and self.spec.pop:
            payload=self.read(self.p.inputs[0],'bits');tag=self.read(self.p.inputs[0],'tag')
            ref=self.assign(self.temp(),f'icmp slt i64 {tag}, 0')
            self.out(f'br i1 {ref}, label %{region}_release_condition, label %{region}_branch_ready')
            self.lines.append(region+'_release_condition:')
            ptr=self.assign(self.temp(),f'inttoptr i64 {payload} to ptr')
            counter=self.gep(ptr,self.m.c['JS_ASM_REFCOUNT'])
            old=self.assign(self.temp(),f'load i32, ptr {counter}, align 1')
            new=self.assign(self.temp(),f'sub i32 {old}, 1')
            self.out(f'store i32 {new}, ptr {counter}, align 1')
            dead=self.assign(self.temp(),f'icmp sle i32 {new}, 0')
            self.out(f'br i1 {dead}, label %{region}_destroy_condition, label %{region}_branch_ready')
            self.lines.append(region+'_destroy_condition:')
            self.terminal('destroy',['b '+self.m.symbol(f'qjs_bc_destroy_{"cached" if self.cached else "plain"}_{self.spec.name}')],
                          [('x4',payload),('x5',tag),('x10',self.v(displacement))])
            self.lines.append(region+'_branch_ready:')
        mode='cached' if self.cached else 'plain'
        # Tick the caller-context counter in LLVM IR; each bytecode branch
        # outcome keeps its own hot dispatch PC and cold poll exit.
        md=self.m.md('!{!"x28"}')
        ctx=self.assign(self.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
        ptr=self.assign(self.temp(),f'inttoptr i64 {ctx} to ptr');hot=self.interrupt_tick(ptr)
        self.out(f'br i1 {hot}, label %{region}_dispatch, label %{region}_poll')
        bindings=[] if displacement.constant else [('x10',self.v(displacement))]
        if self.output_cached:bindings += [('x0','%entry_payload'),('x1','%entry_tag')]
        for cold in (False,True):
            self.lines.append(region+('_poll:' if cold else '_dispatch:'))
            instructions=flow_tail(branch_spec or self.spec,mode,self.m.apple,self.m.cached,self.output_cached,self.m.trace,
                                  -self.spec.pop*self.m.c['JS_ASM_VALUE_SIZE'],
                                  immediate=displacement.literal if displacement.constant else None,poll=cold)
            self.terminal('poll' if cold else 'dispatch',instructions,bindings)

    def terminator(self,t):
        if t.op in ('store_transition','transition_raise','transition_decline'):
            from transition_ir import terminal
            terminal(self,t);return
        if t.op in ('keyed_start','keyed_result','keyed_route','keyed_candidates','keyed_compared','keyed_fail'):
            from keyed_ir import terminal
            terminal(self,t);return
        if t.op=='keyed_heap_complete':
            from native_ir import symbol
            value=t.args[0]
            self.terminal('keyed_store',['b '+self.m.symbol(symbol('property_key_store_old'))],
                          [('x0',self.v(value.payload)),('x1',self.v(value.tag))]);return
        if t.op in ('ic_miss','ic_special'):
            from feedback_ir import terminal
            terminal(self,t);return
        if t.op=='field_accessor':
            from field_getters import terminal
            terminal(self,t);return
        if t.op=='field_extended':
            from field_backend import terminal
            terminal(self,t);return
        if t.op in ('fusion_branch','fusion_miss'):
            from captured_backend import terminal
            terminal(self,t);return
        if t.op.startswith('native_'):
            from native_backend import terminal
            terminal(self,t);return
        if t.op in ('reference_finish','reference_service'):
            from reference_backend import terminal
            terminal(self,t);return
        if t.op=='local_number_store':
            payload,tag=self.pack(t.args[1]);self.store_value(self.v(t.args[0]),0,payload,tag)
            self.dispatch(-16*self.spec.pop);return
        if t.op=='local_coerce':
            if self.cached and self.spec.pop:self.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
            index=self.assign(self.temp(),f'zext {self.typed(t.args[0])} to i64')
            self.terminal('local_coerce',['b '+self.m.symbol('qjs_bc_local_entry_'+self.spec.name)],[('x3',index)]);return
        if t.op=='heap_complete':
            from heap_backend import complete
            complete(self,t.args[0])
            return
        if t.op=='typed_complete':
            from service_completion import complete
            complete(self,c(0,I32));return
        if t.op in ('atom_convert','atom_property','atom_free','atom_raise','atom_guard_error','atom_alternate'):
            from atom_backend import terminal
            terminal(self,t)
            return
        if t.op=='error_service':
            bindings=[]
            if t.args:bindings=[('x1',self.assign(self.temp(),f'zext {self.typed(t.args[0])} to i64'))]
            self.terminal('error_service',['b '+self.m.symbol('qjs_bc_error_'+t.attrs['role'])],bindings)
            return
        if t.op in ('environment_call','environment_finish','environment_raise'):
            from environment_backend import terminal
            terminal(self,t)
            return
        if t.op=='guard_noop':
            self.dispatch(0,[('x0','%entry_payload'),('x1','%entry_tag')] if self.output_cached else [])
            return
        if t.op=='throw_value':
            payload,tag=self.pack(t.args[0])
            self.terminal('owned_throw',['sub x21, x21, #16','b '+self.m.symbol('qjs_bc_throw_value')],[('x1',payload),('x2',tag)])
            return
        if t.op in ('binding_call','binding_set_finish','binding_raise'):
            from bindings_backend import terminal
            terminal(self,t)
            return
        if t.op=='truthy_continue':
            bindings=[('x0','%entry_payload'),('x1','%entry_tag')] if self.cached else []
            name='qjs_bc_resume_truthy_'+('cached_' if self.cached else '')+self.spec.name
            self.terminal('IR_continuation',['b '+self.m.symbol(name)],bindings)
            return
        if t.op=='invoke':
            from invocation_backend import terminal
            terminal(self,t)
            return
        if t.op in ('service','runtime_finish','runtime_stack_finish','raise','guard_pass','suspend','complete_service','identity','skip_service','plan_error'):
            from runtime_backend import lower_terminal
            lower_terminal(self,t)
        elif t.op=='return':
            payload,tag=self.pack(t.args[0])
            instructions=['sub x21, x21, #16'] if self.spec.pop else []
            instructions += [f'stp x0, x1, [sp, #{self.m.c["JS_ASM_RESULT"]}]',
                             f'mov w0, #{self.m.c["JS_ASM_DONE"]}','b '+self.m.symbol('qjs_bc_resume_native_root_exit')]
            self.terminal('frame_return',instructions,[('x0',payload),('x1',tag)])
        elif t.op=='push_jump':
            self.next(t.args[0],t.args[1])
        elif t.op=='return_to_pc':
            self.dispatch(-self.m.c['JS_ASM_VALUE_SIZE'],pc_target=t.args[0])
        elif t.op=='flow':
            self.flow(t.args[0])
        elif t.op=='stack_commit':
            self.stack_commit(t.args)
        elif t.op=='write_frame':
            self.write_frame(*t.args)
        elif t.op=='jump':
            self.out(f'br label %{self.block(t.args[0])}')
        elif t.op=='branch':
            # Disable the hand-written 2000:1 priors while measuring PGO.
            # Keep the DSL's likely annotations for inspection, but emit no
            # branch profile metadata. Only LLVM's profile-use pass supplies it.
            # if t.attrs.get('likely') is not None:
            #     weights=(2000,1) if t.attrs['likely'] else (1,2000)
            #     md=self.m.md(f'!{{!"branch_weights", i32 {weights[0]}, i32 {weights[1]}}}')
            #     annotation=', !prof '+md
            # Keep the JS class check ahead of native dispatch. This intrinsic
            # emits no instructions and prevents CFG folding into a switch
            # whose case order can put the IR builtin check first.
            if t.attrs.get('call_cold'):
                self.out('call void @llvm.sideeffect()')
            annotation = ''
            if t.attrs.get('call_hot') or t.attrs.get('call_cold'):
                weights = (9, 1) if t.attrs.get('call_hot') else (1, 9)
                md = self.m.md(f'!{{!"branch_weights", i32 {weights[0]}, i32 {weights[1]}}}')
                annotation = ', !prof ' + md
            self.out(f'br i1 {self.v(t.args[0])}, label %{self.block(t.args[1])}, label %{self.block(t.args[2])}'+annotation)
        elif t.op=='slow':
            bindings=[]
            if self.cached:
                bindings=[('x0','%entry_payload'),('x1','%entry_tag')]
            if t.args:
                arg=self.assign(self.temp(),f'zext {self.typed(t.args[0])} to i64')
                bindings.append(('x3',arg))
            target='qjs_bc_resume_reference_'+self.spec.name if not self.cached and self.spec.family=='numeric' and self.spec.name in REFERENCE_NAMES else f'qjs_bc_slow_{"cached" if self.cached else "plain"}_{self.spec.name}'
            self.terminal('slow',['b '+self.m.symbol(target)],bindings)
        else:
            result=t.args[0]
            if InputEffect.RELEASE in self.spec.input_effects:
                # Retain of the result has already occurred in the semantic IR.
                # Release the original receiver. Actual destruction is a cold
                # assembly/C bridge with a fully materialized VM stack.
                receiver=self.p.inputs[self.spec.input_effects.index(InputEffect.RELEASE)]
                payload=self.read(receiver,'bits')
                tag=self.read(receiver,'tag')
                ref=self.assign(self.temp(),f'icmp slt i64 {tag}, 0')
                n=len(self.exits)
                self.out(f'br i1 {ref}, label %release_{n}, label %commit_{n}')
                self.lines.append(f'release_{n}:')
                ptr=self.assign(self.temp(),f'inttoptr i64 {payload} to ptr')
                counter=self.gep(ptr,self.m.c['JS_ASM_REFCOUNT'])
                old=self.assign(self.temp(),f'load i32, ptr {counter}, align 1')
                new=self.assign(self.temp(),f'sub i32 {old}, 1')
                self.out(f'store i32 {new}, ptr {counter}, align 1')
                dead=self.assign(self.temp(),f'icmp sle i32 {new}, 0')
                self.out(f'br i1 {dead}, label %destroy_{n}, label %commit_{n}')
                self.lines.append(f'destroy_{n}:')
                if self.cached and self.spec.family=='indexed':
                    self.store_value('%vmsp',-self.m.c['JS_ASM_VALUE_SIZE'],'%entry_payload','%entry_tag')
                rp,rt=self.pack(result)
                self.terminal('destroy',['b '+self.m.symbol(f'qjs_bc_destroy_{"cached" if self.cached else "plain"}_{self.spec.name}')],
                              [('x0',rp),('x1',rt),('x4',payload),('x5',tag)])
                self.lines.append(f'commit_{n}:')
            self.next(result)

    def manifest(self):
        size,tag=self.m.c['JS_ASM_VALUE_SIZE'],self.m.c['JS_ASM_VALUE_TAG']
        writes=[]
        if self.spec.family=='shuffle':
            writes=[(i-self.spec.pop)*size+lane for i in self.shuffle_write_indices() for lane in (0,tag)]
        elif not self.output_cached and self.spec.family not in ('store','checked_store','clear_frame','flow','return','ret','runtime_stack','suspend','service_plan','invocation','binding','constructor_guard','throw','error','local_numeric'):
            offset=(self.spec.physical_push-self.spec.pop-1)*size
            writes=[offset,offset+tag]
        if self.cached and self.spec.family not in ('shuffle','flow') and (self.spec.pop==0 or self.spec.pop and self.spec.input_effects[0]==InputEffect.KEEP or
                            self.spec.family in ('store','checked_store') or self.spec.family=='indexed' and not self.spec.keep):
            writes += [-size,tag-size]
        if self.spec.family=='binding' and not self.spec.pop and not self.output_cached:writes += [0,tag]
        if self.cached and self.spec.family=='binding' and self.spec.pop:writes += [-size,tag-size]
        if self.cached and self.spec.family=='local_numeric' and self.spec.pop:writes += [-size,tag-size]
        if self.cached and self.spec.family=='invocation':writes += [-size,tag-size]
        if self.spec.family=='service_plan':
            from service_plans import PLANS
            plan=PLANS[self.spec.name]
            if self.service_resume and plan.result in ('value','bool'):
                offset=(self.spec.physical_push-self.spec.pop-1)*size
                writes += [offset,offset+tag]
            if self.cached:writes += [-size,tag-size]
        if self.spec.family=='environment' and self.spec.name=='special_object' and self.p.entry_abi=='environment_value':writes += [0,tag]
        if self.spec.family=='runtime' and self.service_resume:
            from runtime_ir import SERVICES
            if SERVICES[self.spec.service].commit_error:
                offset=(self.spec.physical_push-self.spec.pop-1)*size
                writes += [offset,offset+tag]
        if self.cached and self.spec.family=='suspend' and self.spec.pop:writes += [-size,tag-size]
        if self.spec.family=='runtime_stack' and self.service_resume:
            from runtime_ir import SERVICES
            if SERVICES[self.spec.service].marker:writes += [size,size+tag]
        if self.cached and self.spec.family in ('runtime_stack','runtime_guard'):writes += [-size,tag-size]
        if self.cached and any(b.terminator.op in ('field_accessor','ic_miss','ic_special','keyed_start','keyed_result') for b in self.p.blocks):writes += [-size,tag-size]
        banks=[]
        if self.spec.bank:
            bank=self.spec.bank
            register=None if bank=='var_refs' else self.m.contract['registers'][bank]
            banks=[{'register':'sp' if bank=='var_refs' else register,'bank':bank,'fixed_index':self.spec.fixed_index,
                    'root_offset':self.native_stack_bytes+self.m.c['JS_ASM_STATE_VAR_REFS'] if bank=='var_refs' else None,
                    'indexed':self.spec.family=='local_numeric','writable':self.spec.family in ('store','checked_store','clear_frame','binding','local_numeric') and bank!='var_refs'}]
        for b in self.p.blocks:
            for i in b.instructions:
                if i.op=='transition_atom':
                    record={'register':'x20','bank':'transition.atom','fixed_index':None,'root_offset':-8,'width':4,'writable':False}
                    if record not in banks:banks.append(record)
                if i.op=='feedback_snapshot':
                    record={'register':'x20','bank':'feedback.operand','fixed_index':None,'root_offset':-4,'width':4,'writable':False}
                    if record not in banks:banks.append(record)
                if i.op in ('key_lookup','key_compare'):
                    from keyed_backend import atom_banks
                    for bank,offset,width in atom_banks(i.op):
                        record={'register':self.m.contract['registers']['runtime'],'bank':bank,'fixed_index':None,
                                'root_offset':self.m.c[offset],'width':width,'writable':False}
                        if record not in banks:banks.append(record)
                if i.op=='runtime_megacache':
                    record={'register':self.m.contract['registers']['runtime'],'bank':'feedback.megamorphic','fixed_index':None,
                            'root_offset':self.m.c['JS_ASM_RT_IC_MEGA'],'width':8,'writable':False}
                    if record not in banks:banks.append(record)
                if i.op=='frame_feedback':
                    record={'register':self.m.contract['registers']['constants'],'bank':'feedback.vector','fixed_index':None,
                            'root_offset':self.m.c['JS_ASM_CPOOL_FEEDBACK'],'width':8,'writable':False}
                    if record not in banks:banks.append(record)
                if i.op in ('state_field','state_scalar'):
                    field=(STATE_FIELDS if i.op=='state_field' else STATE_SCALARS)[i.attrs['field']]
                    offset=self.layout_offset(field[1])
                    record={'register':'sp','bank':'state.'+i.attrs['field'],'fixed_index':None,'root_offset':self.native_stack_bytes+offset,'width':4 if field[0]==I32 else 8,'writable':False}
                    if record not in banks:banks.append(record)
                if i.op=='realm_string_prototype':
                    record={'register':self.m.contract['registers']['context'],'bank':'realm.string_prototypes',
                            'fixed_index':None,'root_offset':self.m.c['JS_ASM_CTX_CLASS_PROTO'],'width':8,'writable':False}
                    if record not in banks:banks.append(record)
        reads=None;fusion_window=None
        if self.spec.family=='fusion':
            from captured_branch import window
            writes=[];reads=[];fusion_window=window(self.spec)
            banks.append({'register':'x20','bank':'fusion.bytecode','fixed_index':None,'root_offset':0,'width':fusion_window,'writable':False})
        if self.spec.family=='shuffle':
            reads=self.shuffle_read_slots()
            if self.cached:reads=[slot for slot in reads if slot!=0]
        if self.spec.family=='service_plan':
            reads=sorted(set(range(self.spec.pop))-set(self.p.consumed_slots)-({0} if self.cached else set()))
        if self.p.consumed_slots:reads=sorted(set(range(self.spec.pop))-set(self.p.consumed_slots)-({0} if self.cached else set()))
        return {'name':self.name,'opcode':self.spec.name,'inbound_cached':self.cached,'continuation':self.resume or self.service_resume or self.p.entry_abi in ('truthy_complex','keyed','transition'),
                'entry_abi':self.p.entry_abi,'phase':self.p.phase,'entry_resources':['owned_atom'] if self.p.entry_abi=='atom_result' or self.p.entry_abi.startswith('atom_property_') else [],
                'entry_owners':[v.owner for v,e in zip(self.p.inputs,self.spec.input_effects)
                                if (not self.resume or e!=InputEffect.RELEASE) and v.slot not in self.p.consumed_slots],
                'consumed_by_bridge':[v.owner for v,e in zip(self.p.inputs,self.spec.input_effects)
                                      if self.resume and e==InputEffect.RELEASE or v.slot in self.p.consumed_slots],
                'output_cached':self.output_cached,'pop':self.spec.pop,'push':self.spec.physical_push,
                'registry_push':self.spec.push,'transient_push':self.spec.transient_push,
                'family':self.spec.family,'input_effects':[e.value for e in self.spec.input_effects],
                'cache_input_effect':('preserve_register_top' if self.cached and self.spec.pop==0 and self.spec.family in ('shuffle','flow') else
                                      'materialize_preserved_top' if self.cached and self.spec.pop==0 else 'consume_operand'),
                'intrinsic_length_identity':any(i.op=='typed_array_length_code' for b in self.p.blocks for i in b.instructions),
                'slow_boundary':'delegate_original_operand_stack','pc_advance':0 if self.spec.family=='fusion' or self.p.entry_abi in ('keyed','transition') or self.p.entry_abi.startswith(('service_','binding_','environment_','atom_','field_')) else self.spec.pc_advance,
                'decoder_parts':self.decoder_parts(),
                'decoder':None if self.spec.family=='fusion' else self.spec.decoder,'branch_offset_bits':64 if any(i.op=='branch_offset' for b in self.p.blocks for i in b.instructions) else None,
                'decoder_mode':'peek' if self.spec.family=='flow' else 'advance',
                'call_fixed_argc':self.spec.literal if self.spec.family=='invocation' and self.spec.decoder is None else None,
                'stack_selection':self.spec.family=='service_plan' and self.spec.name=='copy_data_properties',
                'state_slot_offsets':sorted({self.m.c[STATE_SLOTS[i.attrs['field']]] for b in self.p.blocks for i in b.instructions if i.op=='state_slot'}),
                'vm_read_depth':self.spec.pop+self.spec.literal if self.spec.family=='invocation' and self.spec.decoder is None else self.spec.pop,
                'call_argv':any(i.op=='call_argv' for b in self.p.blocks for i in b.instructions),
                'vm_top':any(i.op=='vm_top' for b in self.p.blocks for i in b.instructions),
                'current_opcode':any(i.op=='current_opcode' for b in self.p.blocks for i in b.instructions),
                'transition_atom':any(i.op=='transition_atom' for b in self.p.blocks for i in b.instructions),
                'feedback_snapshot':any(i.op=='feedback_snapshot' for b in self.p.blocks for i in b.instructions),
                'frame_feedback':any(i.op=='frame_feedback' for b in self.p.blocks for i in b.instructions),
                'key_lookup':any(i.op=='key_lookup' for b in self.p.blocks for i in b.instructions),
                'key_compare':any(i.op=='key_compare' for b in self.p.blocks for i in b.instructions),
                'runtime_megacache':any(i.op=='runtime_megacache' for b in self.p.blocks for i in b.instructions),
                'realm_string_prototype':any(i.op=='realm_string_prototype' for b in self.p.blocks for i in b.instructions),
                'double_pair_fast_path':any(b.name=='double_pair' for b in self.p.blocks),
                'typed_store_kinds':sorted({i.attrs['kind'] for b in self.p.blocks for i in b.instructions if i.op=='typed_store'}),
                'fusion_window':fusion_window,
                'binding_index':any(i.op=='binding_index' for b in self.p.blocks for i in b.instructions),
                'pc_snapshot':any(i.op in ('label_position',) for b in self.p.blocks for i in b.instructions),
                'register_snapshots':sorted(self.register_bases),
                'native_stack_bytes':self.native_stack_bytes,'state_source':self.state_source,
                'bank_reads':banks,'value_size':size,
                'vm_read_slots':reads,'vm_writes':sorted(set(writes)),'exits':self.exits}

    def mapping(self):
        return {'opcode':self.spec.name,'instructions':self.body_sources,
                'blocks':[{'id':b.id,'name':b.name,'exit':b.terminator.op} for b in self.p.blocks]}
