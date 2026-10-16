"""Original geometry-only prefixes for checking conservative lone work windows."""
import ast
import copy
import hashlib


def compiled(source,env):
    tree=ast.parse(source)
    functions={n.name:n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
    keep={'LONE_RING_KM','LONE_LOWER_KM','LONE_SKIRT_CELLS','LONE_SKIRT_FRAC'}
    nodes=[]
    for n in tree.body:
        if isinstance(n,ast.Assign):
            names={x.id for t in n.targets for x in ast.walk(t) if isinstance(x,ast.Name)}
            if names & keep:
                assert names<=keep
                nodes.append(copy.deepcopy(n))
    for name in ('lp_step','lp_cone_win','lone_ring'):nodes.append(copy.deepcopy(functions[name]))
    centred=copy.deepcopy(functions['lone_centred_cone']);prefix=[]
    for n in centred.body:
        prefix.append(n)
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='s3_' for t in n.targets):break
    assert isinstance(prefix[-1],ast.Assign) and ast.unparse(prefix[-1]).startswith('s3_ =')
    centred.body=prefix+[ast.Return(ast.Name('s3_',ast.Load()))];nodes.append(centred)
    general=copy.deepcopy(functions['lp_cone']);gp=[]
    for n in general.body:
        gp.append(n)
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='s3_' for t in n.targets):break
    assert ast.unparse(gp[-1]).startswith('s3_ =')
    general.body=gp+[ast.Return(ast.Name('s3_',ast.Load()))];nodes.append(general)
    main=functions['main']
    loop=next(n for n in ast.walk(main) if isinstance(n,ast.For) and ast.unparse(n.target)=='(i_, dl_)' and ast.unparse(n.iter)=='lp_lower')
    body=[]
    for n in loop.body:
        body.append(copy.deepcopy(n))
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='s3_' for t in n.targets):break
    assert ast.unparse(body[-1]).startswith('s3_ =')
    lower=ast.FunctionDef(name='lower_extent',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg='i_')],kwonlyargs=[],kw_defaults=[],defaults=[]),
        body=body+[ast.Return(ast.Name('s3_',ast.Load()))],decorator_list=[])
    nodes.append(lower)
    meta=dict(centred_prefix_ast_sha256=hashlib.sha256(ast.dump(ast.Module(body=prefix,type_ignores=[]),include_attributes=True).encode()).hexdigest(),
        general_prefix_ast_sha256=hashlib.sha256(ast.dump(ast.Module(body=gp,type_ignores=[]),include_attributes=True).encode()).hexdigest(),
        lower_prefix_ast_sha256=hashlib.sha256(ast.dump(ast.Module(body=body,type_ignores=[]),include_attributes=True).encode()).hexdigest(),
        original_geometry_arithmetic_unchanged=True,terrain_arithmetic_executed=False)
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<original lone geometry prefixes>','exec'),env)
    return meta
