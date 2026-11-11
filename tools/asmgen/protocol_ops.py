"""Shared typed protocols; no LLVM text or ordinary/cached variants."""
from pathlib import Path
import re
from operations import Operation
from protocol_ir import Graph,E,V,P,N,W,B,service,SIG

ENABLED=['close_loc','make_loc_ref','make_arg_ref','make_var_ref_ref','make_var_ref','typeof','iterator_next',
         'using_dispose','using_dispose_async','using_dispose_merge','using_dispose_end']
PREFIX={n:'Lbind_' for n in ('close_loc','make_loc_ref','make_arg_ref','make_var_ref_ref','make_var_ref')}
PREFIX.update({'typeof':'Larith_','iterator_next':'Liter_'})
PREFIX.update({n:'Lcontrol_' for n in ENABLED if n.startswith('using_')})
FORMAT={'loc':'u16','u16':'u16','u8':'u8','atom':'u32','npop':'u16','npop_u16':'npop_u16','atom_u8':'atom_u8','atom_u16':'atom_u16','atom_label_u8':'atom_label_u8','loc8':'u8'}

def protocol_operations():
    registry={m[0]:(int(m[1]),int(m[2]),m[3]) for m in re.findall(r'^DEF\(\s*(\w+),\s*\d+,\s*(\d+),\s*(\d+),\s*(\w+)\)',(Path(__file__).resolve().parents[2]/'quickjs-opcode.h').read_text(),re.M)}
    return [Operation(n,'protocol',registry[n][0],push_count=registry[n][1],decoder=FORMAT.get(registry[n][2])) for n in ENABLED]

# C prototypes and consumption are declared once for all protocol descriptions.
service('close_slot','js_asm_binding_close_slot',P,(W,))
service('close_ref','js_asm_binding_close',None,(P,))
service('null_object','js_asm_binding_null_object',V)
service('capture','js_asm_binding_capture',P,(W,W),resource='ref')
service('existing_ref','js_asm_binding_existing_ref',P,(W,))
service('attach_ref','js_asm_binding_add_ref_property',P,(P,W))
service('free_ref','js_asm_binding_free_ref',None,(P,),consumes=(0,))
service('binding_atom','js_asm_binding_atom_value',V,(W,))
service('global_ref','js_asm_binding_global_ref',W,(W,P))
service('typeof_object','js_asm_typeof_object',W,(V,),context=True)
service('typeof_string','js_asm_typeof_string',V,(W,),context=True)
service('call','js_asm_rt_call',V,(V,V,W,P))
service('dispose','js_asm_control_dispose_call',V,(V,V))
service('get_exception','js_asm_control_get_exception',V)
service('suppressed','js_asm_control_suppressed',V,(V,V))
service('throw','js_asm_control_throw',None,(V,),consumes=(0,))


def close(p,c):
    idx=p.decode('u16','index');slot=p.call('close_slot',idx,out='slot')
    ref=p.set('ref',p.load(slot,P));done=p.block('done');active=p.block('captured')
    p.branch(p.eq(ref,p.const(0,P)),done,active);p.at(active);p.call('close_ref',ref);p.write(slot,p.const(0,P));p.jump(done)
    p.at(done);p.finish()


def make_ref(p,c):
    atom=p.decode('u32','atom')
    if p.spec.name=='make_var_ref':
        status=p.call('global_ref',atom,p.top(),out='status');error=p.block('error');p.check(status,error);p.sp(32);p.finish();p.at(error);p.error();return
    index=p.decode('u16','index')
    obj=p.check_value('null_object',out='object');p.putvm(0,obj);p.sp(16)
    if p.spec.name=='make_var_ref_ref':
        ref=p.call('existing_ref',index,out='ref');counter=p.addptr(ref,-4);p.write(counter,p.binary('add',p.load(counter,W),1),False)
    else:
        ref=p.call('capture',index,p.const(int(p.spec.name=='make_arg_ref'),W),out='ref')
        error=p.block('capture_error');p.guard(p.ne(ref,p.const(0,P)),error);success=p.current
        p.at(error);p.null(ref);p.error();p.at(success)
    cell=p.call('attach_ref',p.cast(p.bits(p.vm(-16)),P),atom,out='cell')
    bad,good=p.block('attach_error'),p.block('attach_ok');p.branch(p.eq(cell,p.const(0,P)),bad,good)
    p.at(bad);p.call('free_ref',ref);p.error()
    p.at(good);p.write(cell,ref)
    key=p.call('binding_atom',atom,out='key');p.putvm(0,key);p.sp(16);p.finish()


def typeof(p,c):
    tag=p.set('tag',p.tag(p.vm(-16)));result=p.block('make_string')
    cases=[(0,'number'),(8,'number'),(3,'undefined'),(1,'boolean'),(2,'object'),(7,'bigint'),
           (c['JS_ASM_TAG_BIG_INT'],'bigint'),(c['JS_ASM_TAG_SYMBOL'],'symbol'),
           (c['JS_ASM_TAG_STRING'],'string'),(c['JS_ASM_TAG_STRING_ROPE'],'string')]
    atoms={name:i+1 for i,name in enumerate(re.findall(r'^DEF\((\w+),',(Path(__file__).resolve().parents[2]/'quickjs-atom.h').read_text(),re.M))}
    for value,name in cases:
        yes,no=p.block('type_'+name),p.block('next_type');p.branch(p.eq(tag,value),yes,no)
        p.at(yes);p.set('atom',p.const(atoms[name],W));p.jump(result);p.at(no)
    object,unknown=p.block('object_type'),p.block('unknown_type');p.branch(p.eq(tag,-1),object,unknown)
    p.at(object);p.call('typeof_object',p.vm(-16),out='atom');p.jump(result)
    p.at(unknown);p.set('atom',p.const(atoms['unknown'],W));p.jump(result)
    p.at(result);p.release(p.vm(-16));value=p.call('typeof_string',p.var('atom'),out='string');p.putvm(-16,value);p.finish()


def iterator_next(p,c):
    result=p.check_value('call',p.vm(-48),p.vm(-64),p.const(1,W),p.addptr(p.top(),-16),out='result')
    p.release(p.vm(-16));p.putvm(-16,result);p.finish()


def using(p,c):
    name=p.spec.name
    if name=='using_dispose_end':
        value=p.set('end_value',p.vm(-16));p.sp(-16);skip,throw=p.block('empty'),p.block('throw')
        p.branch(p.eq(p.tag(value),4),skip,throw);p.at(skip);p.finish();p.at(throw);p.call('throw',value);p.error();return
    if name=='using_dispose_merge':
        empty,merge=p.block('no_previous'),p.block('merge');p.branch(p.eq(p.tag(p.vm(-32)),4),empty,merge)
        p.at(empty);p.putvm(-32,p.vm(-16));p.sp(-16);p.finish();p.at(merge)
        result=p.call('suppressed',p.vm(-32),p.vm(-16),out='result');p.release(p.vm(-32));p.release(p.vm(-16))
        write_suppressed(p,result,-32);p.sp(-16);p.finish();return
    idx=p.decode('u16','index');pointer=p.set('resource_slot',p.addptr(p.reg('locals'),p.binary('mul',p.cast(idx,N),16)))
    value=p.set('resource',p.load(pointer));tag=p.binary('sub',p.tag(value),2)
    skip,invoke=p.block('empty_resource'),p.block('dispose_resource');p.branch(p.cmp('ule',tag,2),skip,invoke)
    p.at(skip)
    if name.endswith('_async'):p.putvm(0,p.value());p.sp(16)
    p.finish();p.at(invoke)
    result=p.call('dispose',value,p.load(p.addptr(pointer,16)),out='dispose_result')
    if name.endswith('_async'):
        error=p.block('dispose_error');p.check(result,error);p.putvm(0,result);p.sp(16);p.finish();p.at(error);p.release(result);p.error();return
    error,success=p.block('dispose_exception'),p.block('disposed');p.branch(p.eq(p.tag(result),6),error,success)
    p.at(success);p.release(result);p.finish();p.at(error);p.consume(result)
    exception=p.call('get_exception',out='exception');empty,merge=p.block('first_exception'),p.block('suppress_previous')
    p.branch(p.eq(p.tag(p.vm(-16)),4),empty,merge)
    p.at(empty);p.putvm(-16,exception);p.finish();p.at(merge)
    combined=p.call('suppressed',p.vm(-16),exception,out='combined');p.release(p.vm(-16));p.release(exception)
    write_suppressed(p,combined,-16);p.finish()


def write_suppressed(p,value,offset):
    error,good,done=p.block('suppressed_error'),p.block('suppressed_ok'),p.block('suppressed_done')
    p.branch(p.eq(p.tag(value),6),error,good);p.at(error);p.consume(value);p.call('get_exception',out='stored_exception');p.jump(done)
    p.at(good);p.set('stored_exception',value);p.jump(done);p.at(done);p.putvm(offset,p.var('stored_exception'))


def describe_protocol(spec,constants):
    p=Graph(spec)
    if spec.name=='close_loc':close(p,constants)
    elif spec.name.startswith('make_'):make_ref(p,constants)
    elif spec.name=='typeof':typeof(p,constants)
    elif spec.name=='iterator_next':iterator_next(p,constants)
    elif spec.name.startswith('using_dispose'):using(p,constants)
    else:raise ValueError('missing protocol '+spec.name)
    return p
