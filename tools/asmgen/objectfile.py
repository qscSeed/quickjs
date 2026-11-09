"""Small read-only ELF64/Mach-O object view plus a size-preserving DWARF fixup.

The fixup moves our inherited-root-frame CFI to PC zero in each FDE. LLVM's
instrumentation may precede the entry inline-asm CFI, but changes no stack/frame
register. No instruction, section size, address or relocation is rewritten.
"""
from dataclasses import dataclass
import struct


@dataclass(frozen=True)
class Section:
    name: str
    offset: int
    size: int
    address: int
    relocations: int = 0
    relocation_count: int = 0


class ObjectFile:
    def __init__(self,data):
        self.data=bytearray(data)
        self.sections={}
        self.symbols={}
        if data[:4]==b'\xcf\xfa\xed\xfe':
            self.format='macho'
            self.macho()
        elif data[:4]==b'\x7fELF':
            self.format='elf'
            self.elf()
        else:
            raise ValueError('handler compiler requires an ELF64 or Mach-O object')

    def macho(self):
        cpu=struct.unpack_from('<I',self.data,4)[0]
        if cpu!=0x100000c:
            raise ValueError('expected little-endian ARM64 Mach-O')
        commands=struct.unpack_from('<I',self.data,16)[0]
        pos=32
        symtab=None
        sections=[]
        for _ in range(commands):
            command,size=struct.unpack_from('<II',self.data,pos)
            if command==0x19:  # LC_SEGMENT_64
                count=struct.unpack_from('<I',self.data,pos+64)[0]
                for j in range(count):
                    p=pos+72+80*j
                    name=bytes(self.data[p:p+16]).split(b'\0')[0].decode()
                    addr,length,offset,_,reloc,nreloc=struct.unpack_from('<QQIIII',self.data,p+32)
                    section=Section(name,offset,length,addr,reloc,nreloc)
                    self.sections[name]=section
                    sections.append(section)
            elif command==2:
                symtab=struct.unpack_from('<IIII',self.data,pos+8)
            pos+=size
        if symtab:
            symoff,count,stroff,strsize=symtab
            strings=self.data[stroff:stroff+strsize]
            for i in range(count):
                index,typ,section,desc,value=struct.unpack_from('<IBBHQ',self.data,symoff+16*i)
                name=bytes(strings[index:]).split(b'\0')[0].decode()
                if (typ & 0xe)==0xe and section:
                    self.symbols[name]=(value,sections[section-1].name)

    def elf(self):
        if self.data[4:6]!=b'\x02\x01' or struct.unpack_from('<H',self.data,18)[0]!=183:
            raise ValueError('expected little-endian AArch64 ELF64')
        shoff=struct.unpack_from('<Q',self.data,40)[0]
        shentsize,count,strings_index=struct.unpack_from('<HHH',self.data,58)
        headers=[struct.unpack_from('<IIQQQQIIQQ',self.data,shoff+i*shentsize) for i in range(count)]
        shstrings=headers[strings_index]
        names=self.data[shstrings[4]:shstrings[4]+shstrings[5]]
        section_names=[]
        for h in headers:
            name=bytes(names[h[0]:]).split(b'\0')[0].decode()
            section_names.append(name)
            self.sections[name]=Section(name,h[4],h[5],h[3])
        for h in headers:
            if h[1]!=2:
                continue
            strheader=headers[h[6]]
            strings=self.data[strheader[4]:strheader[4]+strheader[5]]
            for pos in range(h[4],h[4]+h[5],h[9]):
                name,info,other,section,value,size=struct.unpack_from('<IBBHQQ',self.data,pos)
                if section and section<count:
                    text=bytes(strings[name:]).split(b'\0')[0].decode()
                    self.symbols[text]=(value,section_names[section])

    def section(self,*names):
        for name in names:
            if name in self.sections:
                return self.sections[name]
        raise ValueError('missing object section: '+str(names))


def uleb(data,pos):
    value=shift=0
    while True:
        byte=data[pos];pos+=1
        value |= (byte&127)<<shift
        if not byte&128:
            return value,pos
        shift+=7


def sleb(data,pos):
    value=shift=0
    while True:
        byte=data[pos];pos+=1
        value |= (byte&127)<<shift
        shift+=7
        if not byte&128:
            return value-(1<<shift) if byte&64 else value,pos


def encoded_size(encoding):
    kind=encoding&15
    if kind in (0,4,12):return 8
    if kind in (3,11):return 4
    if kind in (2,10):return 2
    raise ValueError('unsupported EH pointer encoding')


def fix_root_cfi(obj,expected,frame):
    section=obj.section('__eh_frame','.eh_frame')
    data=obj.data
    pos=section.offset
    end=pos+section.size
    cies={}
    found=patched=0
    # The exact instruction sequence is defined by the common entry ABI, not
    # compiler textual output. It is checked in full before changing any byte.
    def encode(value):
        result=bytearray()
        while value>=128:
            result.append((value&127)|128);value>>=7
        result.append(value)
        return bytes(result)
    while pos+4<=end:
        length=struct.unpack_from('<I',data,pos)[0]
        if length==0:
            pos+=4;continue
        if length==0xffffffff or pos+4+length>end:
            raise ValueError('unsupported/malformed EH frame entry')
        stop=pos+4+length
        cie=struct.unpack_from('<I',data,pos+4)[0]
        p=pos+8
        if cie==0:
            version=data[p];p+=1
            start=p
            while data[p]:p+=1
            augmentation=bytes(data[start:p]).decode();p+=1
            code_align,p=uleb(data,p)
            data_align,p=sleb(data,p)
            _,p=uleb(data,p)
            encoding=0
            if augmentation.startswith('z'):
                size,p=uleb(data,p);finish=p+size
                # Clang's handler CIE uses zR; reject unsupported augmentation
                # rather than guessing at its representation.
                if augmentation!='zR':
                    raise ValueError('unsupported handler CIE augmentation '+augmentation)
                encoding=data[p];p=finish
            if version!=1 or code_align!=1 or data_align not in (-4,-8):
                raise ValueError('unsupported handler CIE')
            cies[pos]=(augmentation,encoding,data_align)
        else:
            ciepos=pos+4-cie
            augmentation,encoding,data_align=cies[ciepos]
            offsets=[(int(reg),offset) for reg,offset in frame['saved_registers'].items()]
            root=b'\x0c'+encode(frame['cfa_register'])+encode(frame['size'])+b''.join(bytes([0x80+r])+encode(offset//data_align) for r,offset in offsets)
            p+=2*encoded_size(encoding)
            if augmentation.startswith('z'):
                size,p=uleb(data,p);p+=size
            program=bytes(data[p:stop])
            start=program.find(root)
            if start>=0:
                if program[start+len(root):].strip(b'\0'):
                    raise ValueError('unexpected CFI after inherited root frame')
                # Only PC advances/NOPs may precede the inherited root rules.
                q=0
                while q<start:
                    opcode=program[q]
                    count=1 if opcode==0 or 0x40<=opcode<=0x7f else {2:2,3:3,4:5}.get(opcode)
                    if count is None or q+count>start:
                        raise ValueError('unexpected CFI before inherited root frame')
                    if opcode:
                        data[p+q:p+q+count]=b'\0'*count
                        patched+=1
                    q+=count
                found+=1
        pos=stop
    if found!=expected:
        raise ValueError(f'expected {expected} inherited-root FDEs, found {found}')
    return {'root_frame_fdes':found,'entry_pc_advances_removed':patched}
