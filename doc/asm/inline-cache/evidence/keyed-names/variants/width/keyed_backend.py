"""Lower closed key-normalization primitives to ordinary readonly LLVM IR.

No allocation, mutation or C call occurs between hash/candidate/compare phases.
The runtime owns atom chains; scalar width-specific comparisons avoid hidden
callee-save spills in both release and standard profile-instrumented objects.
"""

ATOM_BANKS=(('atoms.hash_size','JS_ASM_RT_ATOM_HASH_SIZE',4),
            ('atoms.hash','JS_ASM_RT_ATOM_HASH',8),
            ('atoms.array','JS_ASM_RT_ATOM_ARRAY',8))


def atom_banks(op):return ATOM_BANKS[:2] if op=='key_lookup' else ATOM_BANKS[2:]


class KeyAtom:
    def __init__(self,f,i,lhs):
        self.f=f;self.i=i;self.lhs=lhs;self.prefix=i.op+'_'+str(i.result.id)

    def name(self,s):return self.prefix+'_'+s
    def label(self,s):self.f.lines.append(self.name(s)+':')
    def value(self,code):return self.f.assign(self.f.temp(),code)
    def emit(self,code):self.f.out(code)
    def go(self,s,scalar=False):
        suffix=''
        if scalar:
            properties=[self.f.m.md('!{!"llvm.loop.vectorize.enable", i1 false}'),
                        self.f.m.md('!{!"llvm.loop.interleave.count", i32 1}'),
                        self.f.m.md('!{!"llvm.loop.unroll.disable"}')]
            number=len(self.f.m.metadata)
            loop=self.f.m.md('distinct !{!'+str(number)+', '+', '.join(properties)+'}')
            suffix=', !llvm.loop '+loop
        self.emit('br label %'+self.name(s)+suffix)
    def branch(self,test,yes,no):self.emit(f'br i1 {test}, label %{self.name(yes)}, label %{self.name(no)}')
    def phi(self,name,type,inputs):
        result=self.f.temp()
        self.f.assign(result,'phi '+type+' '+', '.join(f'[ {v}, %{self.name(b)} ]' for v,b in inputs))
        return result
    def load(self,base,offset,type='i32',align=4):
        address=self.f.gep(base,offset)
        return self.value(f'load {type}, ptr {address}, align {align}')
    def dimensions(self,pointer):
        word=self.load(pointer,0)
        length=self.value(f'and i32 {word}, 2147483647')
        width=self.value(f'lshr i32 {word}, 31')
        wide=self.value(f'icmp ne i32 {width}, 0')
        mask=self.value(f'select i1 {wide}, i32 65535, i32 255')
        return length,self.value(f'zext i32 {width} to i64'),mask
    def char(self,pointer,index,width,mask):
        # str8 has a trailing NUL. A masked unaligned i16 read of its final
        # character is therefore in-bounds, including mixed 8/16-bit compares.
        index=self.value(f'zext i32 {index} to i64')
        offset=self.value(f'shl i64 {index}, {width}')
        data=self.f.gep(pointer,self.f.m.c['JS_ASM_STRING_DATA'])
        address=self.value(f'getelementptr i8, ptr {data}, i64 {offset}')
        char=self.value(f'load i16, ptr {address}, align 1')
        char=self.value(f'zext i16 {char} to i32')
        return self.value(f'and i32 {char}, {mask}')

    def hash(self,pointer,length,width):
        prefix='hash'+str(width)
        self.label(prefix+'_entry');self.go(prefix+'_loop')
        self.label(prefix+'_loop');next_hash=self.f.temp();next_index=self.f.temp()
        hash_=self.phi('hash','i32',[('1',prefix+'_entry'),(next_hash,prefix+'_char')])
        index=self.phi('index','i32',[('0',prefix+'_entry'),(next_index,prefix+'_char')])
        remains=self.value(f'icmp ult i32 {index}, {length}');self.branch(remains,prefix+'_char',prefix+'_done')
        self.label(prefix+'_char');ch=self.fixed_char(pointer,index,width);times=self.value(f'mul i32 {hash_}, 263')
        self.f.assign(next_hash,f'add i32 {times}, {ch}');self.f.assign(next_index,f'add i32 {index}, 1');self.go(prefix+'_loop',scalar=True)
        self.label(prefix+'_done');result=self.value(f'and i32 {hash_}, 1073741823');self.go('table')
        return result,prefix+'_done'

    def lower_hash(self):
        key=self.i.args[0];payload=self.f.read(key,'bits');tag=self.f.read(key,'tag')
        integer=self.value(f'icmp eq i64 {tag}, 0');self.branch(integer,'integer','reference')
        self.label('integer');n=self.value(f'trunc i64 {payload} to i32')
        positive=self.value(f'icmp sge i32 {n}, 0');self.branch(positive,'integer_atom','unsupported')
        self.label('integer_atom');int_atom=self.value(f'or i32 {n}, -2147483648');int_atom=self.value(f'zext i32 {int_atom} to i64');self.go('done')
        self.label('reference');string=self.value(f'icmp eq i64 {tag}, -7');symbol=self.value(f'icmp eq i64 {tag}, -8')
        ref=self.value(f'or i1 {string}, {symbol}');self.branch(ref,'header','unsupported')
        self.label('header');pointer=self.value(f'inttoptr i64 {payload} to ptr')
        bits=self.load(pointer,self.f.m.c['JS_ASM_STRING_HASH']);kind=self.value(f'lshr i32 {bits}, 30')
        normal=self.value(f'icmp eq i32 {kind}, 3');direct=self.value(f'and i1 {symbol}, {normal}')
        self.branch(direct,'symbol','inspect_string')
        self.label('symbol');symbol_atom=self.load(pointer,self.f.m.c['JS_ASM_STRING_HASH_NEXT']);symbol_atom=self.value(f'zext i32 {symbol_atom} to i64');self.go('done')
        self.label('inspect_string');self.branch(string,'string','global_symbol')
        self.label('global_symbol');global_=self.value(f'icmp eq i32 {kind}, 2');self.branch(global_,'global_hash','unsupported')
        self.label('global_hash');global_hash=self.value(f'and i32 {bits}, 1073741823');self.go('table')

        self.label('string');length,width,mask=self.dimensions(pointer)
        nonempty=self.value(f'icmp ne i32 {length}, 0');short=self.value(f'icmp ule i32 {length}, 10')
        numeric=self.value(f'and i1 {nonempty}, {short}');self.branch(numeric,'number_start','string_hash')
        self.label('number_start');first=self.char(pointer,'0',width,mask)
        zero=self.value(f'icmp eq i32 {first}, 48');more=self.value(f'icmp ne i32 {length}, 1')
        leading=self.value(f'and i1 {zero}, {more}');self.branch(leading,'string_hash','number_entry')
        self.label('number_entry');self.go('number_loop')
        self.label('number_loop');next_num=self.f.temp();next_index=self.f.temp()
        num=self.phi('num','i64',[('0','number_entry'),(next_num,'number_step')])
        index=self.phi('number_index','i32',[('0','number_entry'),(next_index,'number_step')])
        remains=self.value(f'icmp ult i32 {index}, {length}');self.branch(remains,'number_digit','number_found')
        self.label('number_digit');ch=self.char(pointer,index,width,mask);digit=self.value(f'sub i32 {ch}, 48')
        is_digit=self.value(f'icmp ult i32 {digit}, 10');self.branch(is_digit,'number_check','string_hash')
        self.label('number_check');times=self.value(f'mul i64 {num}, 10');digit64=self.value(f'zext i32 {digit} to i64')
        self.f.assign(next_num,f'add i64 {times}, {digit64}')
        bounded=self.value(f'icmp ule i64 {next_num}, 2147483647');self.branch(bounded,'number_step','string_hash')
        self.label('number_step');self.f.assign(next_index,f'add i32 {index}, 1');self.go('number_loop',scalar=True)
        self.label('number_found');parsed=self.value(f'trunc i64 {num} to i32')
        parsed_atom=self.value(f'or i32 {parsed}, -2147483648');parsed_atom=self.value(f'zext i32 {parsed_atom} to i64');self.go('done')

        self.label('string_hash');canonical=self.value(f'icmp eq i32 {kind}, 1')
        self.branch(canonical,'canonical_hash','hash_width')
        self.label('canonical_hash');canonical_hash=self.value(f'and i32 {bits}, 1073741823');self.go('table')
        self.label('hash_width');wide=self.value(f'icmp ne i64 {width}, 0');self.branch(wide,'hash2_entry','hash1_entry')
        hashes=[self.hash(pointer,length,width) for width in (1,2)]
        self.label('table');hash_=self.phi('hash_value','i32',[(global_hash,'global_hash'),(canonical_hash,'canonical_hash'),*hashes])
        hash64=self.value(f'zext i32 {hash_} to i64');hashed=self.value(f'or i64 {hash64}, 4294967296');self.go('done')
        self.label('unsupported');self.go('done')
        self.label('done');self.f.assign(self.lhs,'phi i64 '+', '.join(f'[ {v}, %{self.name(b)} ]' for v,b in
            [(int_atom,'integer_atom'),(symbol_atom,'symbol'),(parsed_atom,'number_found'),(hashed,'table'),('0','unsupported')]))

    def fixed_char(self,pointer,index,width):
        index=self.value(f'zext i32 {index} to i64')
        data=self.f.gep(pointer,self.f.m.c['JS_ASM_STRING_DATA'])
        type='i8' if width==1 else 'i16'
        address=self.value(f'getelementptr {type}, ptr {data}, i64 {index}')
        char=self.value(f'load {type}, ptr {address}, align 1')
        return self.value(f'zext {type} {char} to i32')
    def compare(self,left,right,length,left_width,right_width):
        prefix='compare'+str(left_width)+str(right_width)
        self.label(prefix+'_entry')
        if left_width==right_width:
            # Equality permits whole-word comparison for either encoding.
            # Check the full word fits in the logical string, then finish the
            # remaining code units individually. Never rely on allocator slack.
            units=8//left_width
            self.go(prefix+'_words')
            self.label(prefix+'_words');word_next=self.f.temp()
            word_index=self.phi('word_index','i32',[('0',prefix+'_entry'),(word_next,prefix+'_word_step')])
            remaining=self.value(f'sub i32 {length}, {word_index}')
            full=self.value(f'icmp uge i32 {remaining}, {units}')
            self.branch(full,prefix+'_word',prefix+'_tail')
            self.label(prefix+'_word')
            index64=self.value(f'zext i32 {word_index} to i64')
            offset=self.value(f'mul i64 {index64}, {left_width}')
            words=[]
            for pointer in (left,right):
                data=self.f.gep(pointer,self.f.m.c['JS_ASM_STRING_DATA'])
                address=self.value(f'getelementptr i8, ptr {data}, i64 {offset}')
                words.append(self.value(f'load i64, ptr {address}, align 1'))
            equal=self.value(f'icmp eq i64 {words[0]}, {words[1]}')
            self.branch(equal,prefix+'_word_step','next')
            self.label(prefix+'_word_step');self.f.assign(word_next,f'add i32 {word_index}, {units}')
            self.go(prefix+'_words',scalar=True)
            self.label(prefix+'_tail');self.go(prefix+'_loop')
            initial=(word_index,prefix+'_tail')
        else:
            self.go(prefix+'_loop');initial=('0',prefix+'_entry')
        self.label(prefix+'_loop');next_index=self.f.temp()
        index=self.phi('index','i32',[initial,(next_index,prefix+'_step')])
        remains=self.value(f'icmp ult i32 {index}, {length}');self.branch(remains,prefix+'_char','found')
        self.label(prefix+'_char');a=self.fixed_char(left,index,left_width);b=self.fixed_char(right,index,right_width)
        equal=self.value(f'icmp eq i32 {a}, {b}');self.branch(equal,prefix+'_step','next')
        self.label(prefix+'_step');self.f.assign(next_index,f'add i32 {index}, 1');self.go(prefix+'_loop',scalar=True)

    def runtime(self):
        reg=self.f.m.contract['registers']['runtime'];md=self.f.m.md('!{!"'+reg+'"}')
        bits=self.value(f'call i64 @llvm.read_register.i64(metadata {md})')
        rt=self.value(f'inttoptr i64 {bits} to ptr');self.f.register_bases[reg]=rt
        return rt

    def lower_lookup(self):
        hash_=self.f.v(self.i.args[1]);rt=self.runtime()
        size=self.load(rt,self.f.m.c['JS_ASM_RT_ATOM_HASH_SIZE'])
        hashes=self.load(rt,self.f.m.c['JS_ASM_RT_ATOM_HASH'],'ptr',8)
        mask=self.value(f'sub i32 {size}, 1');bucket=self.value(f'and i32 {hash_}, {mask}')
        index=self.value(f'zext i32 {bucket} to i64')
        address=self.value(f'getelementptr i32, ptr {hashes}, i64 {index}')
        result=self.value(f'load i32, ptr {address}, align 4');self.go('done')
        self.label('done');self.f.assign(self.lhs,f'add i32 {result}, 0')

    def lower_compare(self):
        key=self.i.args[0];payload=self.f.read(key,'bits');tag=self.f.read(key,'tag')
        index=self.f.v(self.i.args[1]);pointer=self.value(f'inttoptr i64 {payload} to ptr')
        rt=self.runtime();atoms=self.load(rt,self.f.m.c['JS_ASM_RT_ATOM_ARRAY'],'ptr',8)
        wide_index=self.value(f'zext i32 {index} to i64')
        address=self.value(f'getelementptr ptr, ptr {atoms}, i64 {wide_index}')
        candidate=self.value(f'load ptr, ptr {address}, align 8')
        match=self.value(f'icmp eq ptr {candidate}, {pointer}');self.branch(match,'found','content')
        self.label('content');string=self.value(f'icmp eq i64 {tag}, -7');self.branch(string,'string_content','next')
        self.label('string_content');bits=self.load(candidate,self.f.m.c['JS_ASM_STRING_HASH'])
        kind=self.value(f'lshr i32 {bits}, 30');string_atom=self.value(f'icmp eq i32 {kind}, 1')
        self.branch(string_atom,'length','next')
        self.label('length');length,width,mask=self.dimensions(pointer)
        candidate_len,candidate_width,candidate_mask=self.dimensions(candidate)
        same_length=self.value(f'icmp eq i32 {candidate_len}, {length}');self.branch(same_length,'compare_width','next')
        self.label('compare_width');wide=self.value(f'icmp ne i64 {width}, 0');self.branch(wide,'compare_wide','compare_narrow')
        self.label('compare_wide');cw=self.value(f'icmp ne i64 {candidate_width}, 0');self.branch(cw,'compare22_entry','compare21_entry')
        self.label('compare_narrow');cw=self.value(f'icmp ne i64 {candidate_width}, 0');self.branch(cw,'compare12_entry','compare11_entry')
        for a,b in ((1,1),(1,2),(2,1),(2,2)):self.compare(pointer,candidate,length,a,b)
        self.label('next');next_index=self.load(candidate,self.f.m.c['JS_ASM_STRING_HASH_NEXT'])
        next64=self.value(f'zext i32 {next_index} to i64');self.go('done')
        self.label('found');found=self.value(f'or i64 {wide_index}, 4294967296');self.go('done')
        self.label('done');self.f.assign(self.lhs,f'phi i64 [ {next64}, %{self.name("next")} ], [ {found}, %{self.name("found")} ]')


def instruction(f,i,lhs):
    lowering=KeyAtom(f,i,lhs)
    {'key_hash':lowering.lower_hash,'key_lookup':lowering.lower_lookup,'key_compare':lowering.lower_compare}[i.op]()
