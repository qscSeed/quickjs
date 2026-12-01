from pathlib import Path
p=Path('tools/asmgen/keyed_backend.py');s=p.read_text();at=s.index('    def lower_hash(')
s=s[:at]+'''    def hash(self,pointer,length,width):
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

'''+s[at:]
a=s.index("        self.branch(canonical,'canonical_hash','hash_entry')");b=s.index("        hash64=self.value",a)
s=s[:a]+'''        self.branch(canonical,'canonical_hash','hash_width')
        self.label('canonical_hash');canonical_hash=self.value(f'and i32 {bits}, 1073741823');self.go('table')
        self.label('hash_width');wide=self.value(f'icmp ne i64 {width}, 0');self.branch(wide,'hash2_entry','hash1_entry')
        hashes=[self.hash(pointer,length,width) for width in (1,2)]
        self.label('table');hash_=self.phi('hash_value','i32',[(global_hash,'global_hash'),(canonical_hash,'canonical_hash'),*hashes])
'''+s[b:];p.write_text(s)
