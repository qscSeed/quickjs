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
    registry={m[0]:(int(m[1]),int(m[2]),m[3]) for m in re.findall(r'^(?:DEF|IC)\(\s*(\w+),\s*\d+,\s*(\d+),\s*(\d+),\s*(\w+)\)',(Path(__file__).resolve().parents[2]/'quickjs-opcode.h').read_text(),re.M)}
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
    elif spec.name in ('get_ref_value','put_ref_value'):ref_value(p,constants)
    elif spec.name.startswith('with_'):with_binding(p,constants)
    elif spec.name.startswith('define_method'):define_method(p,constants)
    elif spec.name in ('nip_catch','iterator_close','iterator_call'):iterator_extra(p,constants)
    elif spec.name in ('array_from','apply','eval','apply_eval'):dynamic_call(p,constants)
    elif spec.name=='init_ctor':init_constructor(p,constants)
    elif spec.name=='get_array_el3':get_array_slow(p,constants)
    else:raise ValueError('missing protocol '+spec.name)
    return p

# References, with-environment and method descriptors.
service('atom','js_asm_rt_atom',W,(V,),resource='atom')
service('free_atom','js_asm_rt_free_atom',None,(W,),consumes=(0,))
service('has','js_asm_rt_has',W,(V,W))
service('strict','js_asm_rt_strict',W)
service('get','js_asm_rt_get',V,(V,W,V))
service('set','js_asm_rt_set',W,(V,W,V,V),consumes=(2,))
service('global','js_asm_rt_global',V,resource=None)
service('undefined','js_asm_rt_undefined_ref',None,(W,))
service('unscopable','js_asm_rt_unscopable',W,(V,W))
service('delete_nothrow','js_asm_rt_delete_nothrow',W,(V,W))
service('atom_value','js_asm_rt_atom_value',V,(W,))
service('method_properties','js_asm_rt_method_properties',W,(V,W,W,V))
for _kind in ('value','getter','setter'):service('descriptor_'+_kind,'js_asm_rt_descriptor_'+_kind,W,(V,W,V,W))
service('key','js_asm_rt_key',V,(V,))
service('get_key','js_asm_rt_get_key',V,(V,V),consumes=(1,))
service('null_property','js_asm_rt_null_property',None)
service('iterator_close','js_asm_iter_close',W,(V,))
service('stack_base','js_asm_iter_stack_base',P)
service('bad_nip','js_asm_iter_bad_nip',None)
service('return_method','js_asm_rt_return_method',V,(V,))
service('throw_method','js_asm_rt_throw_method',V,(V,))
service('call_free','js_asm_rt_call_free',V,(V,V,W,P),consumes=(0,))


def convert_atom(p,value):
    atom=p.call('atom',value,out='atom');error=p.block('atom_failure');p.guard(p.ne(atom,0),error);ok=p.current
    p.at(error);p.null(atom);p.error();p.at(ok);return atom


def ref_value(p,c):
    put=p.spec.name=='put_ref_value';atom=convert_atom(p,p.vm(-32 if put else -16))
    undefined,error=p.block('undefined_reference'),p.block('reference_error')
    if put:
        global_object,has=p.block('global_reference'),p.block('has_reference')
        p.branch(p.eq(p.tag(p.vm(-48)),3),global_object,has)
        p.at(global_object);strict=p.call('strict',out='strict');p.guard(p.eq(strict,0),undefined)
        global_value=p.call('global',out='global');copy=p.retain(global_value,'global_copy');p.putvm(-48,copy);p.jump(has)
        p.at(has);exists=p.call('has',p.vm(-48),atom,out='exists');p.check(exists,error)
        set_value,missing=p.block('set_value'),p.block('missing_value');p.branch(p.ne(exists,0),set_value,missing)
        p.at(missing);strict=p.call('strict',out='strict');p.guard(p.eq(strict,0),undefined);p.jump(set_value)
        p.at(set_value);status=p.call('set',p.vm(-48),atom,p.vm(-16),p.vm(-48),out='status')
        p.call('free_atom',atom);p.release(p.vm(-32));p.release(p.vm(-48));p.sp(-48)
        final_error=p.block('set_failed');p.check(status,final_error);p.finish();p.at(final_error);p.error()
    else:
        has=p.block('has_reference');p.branch(p.eq(p.tag(p.vm(-32)),3),undefined,has)
        p.at(has);exists=p.call('has',p.vm(-32),atom,out='exists');p.check(exists,error)
        read,missing,done=p.block('read_reference'),p.block('missing_reference'),p.block('reference_result')
        p.branch(p.ne(exists,0),read,missing)
        p.at(missing);strict=p.call('strict',out='strict');p.guard(p.eq(strict,0),undefined)
        p.set('value',p.value());p.jump(done)
        p.at(read);p.call('get',p.vm(-32),atom,p.vm(-32),out='value');p.jump(done)
        p.at(done);p.call('free_atom',atom)
        result=p.var('value');bad=p.block('get_failed');p.check(result,bad);p.putvm(0,result);p.sp(16);p.finish()
        p.at(bad);p.release(result);p.error()
    p.at(undefined);p.call('undefined',atom);p.jump(error)
    p.at(error);p.call('free_atom',atom);p.error()


def with_binding(p,c):
    name=p.spec.name;atom=p.decode('u32','atom');base=p.set('label_base',p.pc());offset=p.decode('i32','label_offset')
    target=p.set('target',p.binary('add',base,p.cast(offset,N,True)));flag=p.decode('u8','scope_flag')
    error,missing,matched=p.block('with_error'),p.block('with_missing'),p.block('with_matched')
    exists=p.call('has',p.vm(-16),atom,out='exists');p.check(exists,error);p.guard(p.ne(exists,0),missing)
    check=p.block('check_unscopable');p.branch(p.eq(flag,0),matched,check)
    p.at(check);hidden=p.call('unscopable',p.vm(-16),atom,out='hidden');p.check(hidden,error);p.guard(p.eq(hidden,0),missing);p.jump(matched)
    p.at(matched)
    if name in ('with_get_var','with_put_var','with_get_ref'):
        status=p.call('has',p.vm(-16),atom,out='exists_again');p.check(status,error)
        access,absent=p.block('with_access'),p.block('with_absent');p.branch(p.ne(status,0),access,absent)
        p.at(absent)
        if name!='with_get_ref':
            strict=p.call('strict',out='strict');undefined=p.block('with_undefined');p.guard(p.eq(strict,0),undefined);continued=p.current
            p.at(undefined);p.call('undefined',atom);p.jump(error);p.at(continued)
        if name=='with_put_var':p.jump(access)
        else:
            p.set('value',p.value());result=p.block('with_value');p.jump(result)
        p.at(access)
        if name=='with_put_var':
            status=p.call('set',p.vm(-16),atom,p.vm(-32),p.vm(-16),out='status');p.release(p.vm(-16));p.sp(-32)
            p.check(status,error);p.setpc(target);p.finish()
        else:
            value=p.check_value('get',p.vm(-16),atom,p.vm(-16),out='value');p.jump(result)
            p.at(result)
            if name=='with_get_var':p.release(p.vm(-16));p.putvm(-16,p.var('value'))
            else:p.putvm(0,p.var('value'));p.sp(16)
            p.setpc(target);p.finish()
    elif name=='with_delete_var':
        status=p.call('delete_nothrow',p.vm(-16),atom,out='status');p.check(status,error);p.release(p.vm(-16));p.putvm(-16,p.pair(p.cast(status,N),p.const(1)));p.setpc(target);p.finish()
    else:
        key=p.call('atom_value',atom,out='key');p.putvm(0,key);p.sp(16);p.setpc(target);p.finish()
    p.at(missing);p.release(p.vm(-16));p.sp(-16);p.finish();p.at(error);p.error()


def define_method(p,c):
    computed=p.spec.name.endswith('_computed')
    atom=convert_atom(p,p.vm(-32)) if computed else p.decode('u32','atom')
    hint=p.decode('u8','hint');kind=p.set('kind',p.binary('and',hint,3))
    base=p.set('base_flags',p.binary('or',p.const(0x4501,W),p.binary('and',hint,4)))
    value,accessor,flags_done=p.block('value_descriptor'),p.block('accessor_descriptor'),p.block('flags_done')
    p.branch(p.eq(kind,0),value,accessor);p.at(value);p.set('flags',p.binary('or',base,0x2202));p.jump(flags_done)
    p.at(accessor);getter,setter=p.block('getter_flags'),p.block('setter_flags');p.branch(p.eq(kind,1),getter,setter)
    p.at(getter);p.set('flags',p.binary('or',base,0x800));p.jump(flags_done)
    p.at(setter);p.set('flags',p.binary('or',base,0x1000));p.jump(flags_done);p.at(flags_done)
    receiver=-48 if computed else -32
    status=p.call('method_properties',p.vm(-16),atom,p.var('flags'),p.vm(receiver),out='status')
    cleanup=p.block('method_cleanup');p.guard(p.cmp('sge',status,0),cleanup)
    for code,role in ((0,'value'),(1,'getter')):
        yes,no=p.block('descriptor_'+role),p.block('descriptor_next');p.branch(p.eq(kind,code),yes,no)
        p.at(yes);p.call('descriptor_'+role,p.vm(receiver),atom,p.vm(-16),p.var('flags'),out='status');p.jump(cleanup);p.at(no)
    p.call('descriptor_setter',p.vm(receiver),atom,p.vm(-16),p.var('flags'),out='status');p.jump(cleanup)
    p.at(cleanup);p.release(p.vm(-16))
    if computed:p.call('free_atom',atom);p.release(p.vm(-32))
    p.sp(-32 if computed else -16);error=p.block('method_failed');p.check(p.var('status'),error);p.finish();p.at(error);p.error()


def iterator_extra(p,c):
    name=p.spec.name
    if name=='nip_catch':
        p.set('saved',p.vm(-16));p.sp(-16);base=p.call('stack_base',out='base');scan=p.block('catch_scan');p.jump(scan);p.at(scan)
        missing=p.block('missing_catch');p.guard(p.cmp('ugt',p.top(),base),missing)
        found,discard=p.block('catch_found'),p.block('discard_stack');p.branch(p.eq(p.tag(p.vm(-16)),5),found,discard)
        p.at(discard);p.set('discarded',p.vm(-16));p.sp(-16);p.release(p.var('discarded'));p.jump(scan)
        p.at(found);p.putvm(-16,p.var('saved'));p.finish();p.at(missing);p.call('bad_nip');p.release(p.var('saved'));p.error();return
    if name=='iterator_close':
        p.sp(-16);p.release(p.vm(-16));p.sp(-16);done,close=p.block('closed'),p.block('close_iterator')
        p.branch(p.eq(p.tag(p.vm(-16)),3),done,close);p.at(close)
        status=p.call('iterator_close',p.vm(-16),out='status');error=p.block('close_error');p.guard(p.eq(status,0),error)
        p.release(p.vm(-16));p.jump(done);p.at(done);p.sp(-16);p.finish();p.at(error);p.error();return
    flags=p.decode('u8','flags');return_method,throw_method,method=p.block('return_method'),p.block('throw_method'),p.block('method')
    p.branch(p.eq(p.binary('and',flags,1),0),return_method,throw_method)
    p.at(return_method);p.call('return_method',p.vm(-64),out='method');p.jump(method)
    p.at(throw_method);p.call('throw_method',p.vm(-64),out='method');p.jump(method)
    p.at(method);m=p.var('method');bad=p.block('method_error');p.check(m,bad)
    absent,invoke,done=p.block('method_absent'),p.block('method_invoke'),p.block('method_done')
    p.branch(p.binary('or',p.eq(p.tag(m),2),p.eq(p.tag(m),3)),absent,invoke)
    p.at(absent);p.consume(m,'immediate');p.set('absent',p.const(1));p.jump(done)
    p.at(invoke);noarg,onearg,args=p.block('no_argument'),p.block('one_argument'),p.block('arguments')
    p.branch(p.ne(p.binary('and',flags,2),0),noarg,onearg)
    p.at(noarg);p.set('argc',p.const(0,W));p.set('argv',p.const(0,P));p.jump(args)
    p.at(onearg);p.set('argc',p.const(1,W));p.set('argv',p.addptr(p.top(),-16));p.jump(args)
    p.at(args);result=p.call('call_free',m,p.vm(-64),p.var('argc'),p.var('argv'),out='result');err=p.block('call_error');p.check(result,err)
    p.release(p.vm(-16));p.putvm(-16,result);p.set('absent',p.const(0));p.jump(done)
    p.at(done);p.putvm(0,p.pair(p.var('absent'),p.const(1)));p.sp(16);p.finish()
    p.at(bad);p.release(m);p.error();p.at(err);p.release(result);p.error()


def get_array_slow(p,c):
    key=p.vm(-16);tag=p.tag(key);read,convert=p.block('read_key'),p.block('convert_key')
    already=p.binary('or',p.eq(tag,0),p.binary('or',p.eq(tag,c['JS_ASM_TAG_STRING']),p.eq(tag,c['JS_ASM_TAG_SYMBOL'])))
    p.branch(already,read,convert);p.at(convert)
    error=p.block('null_receiver');nullish=p.binary('or',p.eq(p.tag(p.vm(-32)),2),p.eq(p.tag(p.vm(-32)),3));p.guard(p.eq(nullish,p.const(0,B)),error)
    converted=p.check_value('key',key,out='converted');p.release(key);p.putvm(-16,converted);p.jump(read)
    p.at(read);copy=p.retain(p.vm(-16),'key_copy');result=p.check_value('get_key',p.vm(-32),copy,out='value');p.putvm(0,result);p.sp(16);p.finish()
    p.at(error);p.call('null_property');p.error()

service('array','js_asm_control_array',V,(W,P))
service('apply','js_asm_control_apply',V,(W,V,P))
service('invoke','js_asm_control_call',V,(V,W,P))
service('is_eval','js_asm_control_is_eval',W,(V,))
service('eval','js_asm_control_eval_value',V,(V,W))
service('build_args','js_asm_control_build_args',P,(V,P),resource='arguments')
service('free_args','js_asm_control_free_args',None,(P,W),consumes=(0,))
service('super','js_asm_control_super',V,(V,))
service('constructor_copy','js_asm_control_constructor_copy',V,(V,V,W,P))
service('not_ctor','js_asm_control_not_ctor',None)


def release_range(p,start,count):
    cursor=p.set('range_cursor',start);left=p.set('range_count',count)
    loop,body,done=p.block('release_range'),p.block('release_element'),p.block('range_released')
    p.jump(loop);p.at(loop);p.branch(p.ne(left,0),body,done);p.at(body)
    p.release(p.load(cursor));p.set('range_cursor',p.addptr(cursor,16));p.set('range_count',p.binary('sub',left,1));p.jump(loop);p.at(done)


def dynamic_call(p,c):
    name=p.spec.name
    if name=='array_from':
        argc=p.decode('u16','argc');values=p.set('values',p.addptr(p.top(),p.binary('mul',p.cast(argc,N),-16)));p.sp(values)
        result=p.check_value('array',argc,values,out='result');p.putvm(0,result);p.sp(16);p.finish();return
    if name=='apply':
        magic=p.decode('u16','magic');result=p.check_value('apply',magic,p.vm(-48),p.addptr(p.top(),-32),out='result')
        release_range(p,p.addptr(p.top(),-48),p.const(3,W));p.sp(-48);p.putvm(0,result);p.sp(16);p.finish();return
    scope=p.decode('u16','scope' if name=='apply_eval' else 'argc')
    if name=='eval':
        argc=scope;scope=p.decode('u16','scope');argv=p.set('argv',p.addptr(p.top(),p.binary('mul',p.cast(argc,N),-16)))
        function=p.set('function',p.load(p.addptr(argv,-16)),True)
    else:
        p.declare('argc',W)
        argv=p.call('build_args',p.vm(-16),p.fieldptr('argc'),out='argv');error=p.block('arguments_error')
        p.guard(p.ne(argv,p.const(0,P)),error);okay=p.current;p.at(error);p.null(argv);p.error();p.at(okay)
        p.emit('external_result','argc','build_args');argc=p.var('argc');function=p.set('function',p.vm(-32),True)
    direct=p.call('is_eval',function,out='is_eval');ordinary,evaluate,done=p.block('ordinary_call'),p.block('direct_eval'),p.block('call_result')
    p.branch(p.eq(direct,0),ordinary,evaluate);p.at(ordinary);p.call('invoke',function,argc,argv,out='result');p.jump(done)
    p.at(evaluate);empty,source,execute=p.block('empty_source'),p.block('argument_source'),p.block('execute_eval')
    p.branch(p.eq(argc,0),empty,source)
    p.at(empty);p.set('source',p.value(),True);p.jump(execute)
    p.at(source);p.set('source',p.load(argv),True);p.jump(execute)
    p.at(execute);p.call('eval',p.var('source'),scope,out='result');p.jump(done);p.at(done)
    if name=='apply_eval':p.call('free_args',argv,argc)
    result=p.var('result');error=p.block('eval_error');p.check(result,error)
    if name=='eval':
        result_slot=p.set('result_slot',p.addptr(argv,-16));release_range(p,result_slot,p.binary('add',argc,1));p.sp(result_slot)
    else:release_range(p,p.addptr(p.top(),-32),p.const(2,W));p.sp(-32)
    p.putvm(0,result);p.sp(16);p.finish();p.at(error);p.release(result);p.error()


def init_constructor(p,c):
    state=p.reg('state');target=p.load(p.addptr(state,c['JS_ASM_NEW_TARGET']))
    error=p.block('not_constructor');p.guard(p.ne(p.tag(target),3),error)
    sf=p.load(p.addptr(state,c['JS_ASM_STATE_SF']),P)
    layout=__import__('json').loads((Path(__file__).with_name('contract.json')).read_text())['protocol_layout']
    function=p.load(p.addptr(sf,layout['stack_frame.current_function']))
    parent=p.check_value('super',function,out='super_constructor')
    argc=p.load(p.addptr(state,c['JS_ASM_ARGC']),W);argv=p.load(p.addptr(state,c['JS_ASM_ARGV']),P)
    result=p.call('constructor_copy',parent,target,argc,argv,out='result');p.release(parent)
    failed=p.block('constructor_error');p.check(result,failed);p.putvm(0,result);p.sp(16);p.finish();p.at(failed);p.release(result);p.error()
    p.at(error);p.call('not_ctor');p.error()

ENABLED += ['get_ref_value','put_ref_value','define_method','define_method_computed',
            'with_get_var','with_put_var','with_delete_var','with_make_ref','with_get_ref',
            'nip_catch','iterator_close','iterator_call','array_from','apply','eval','apply_eval','init_ctor']
PREFIX.update({n:'Lprop_' for n in ('get_ref_value','put_ref_value','define_method','define_method_computed','get_array_el3')})
PREFIX.update({n:'Liter_' for n in ENABLED if n.startswith('with_') or n in ('nip_catch','iterator_close','iterator_call')})
PREFIX.update({n:'Lcontrol_' for n in ('array_from','apply','eval','apply_eval','init_ctor')})
