"""Optional native acceleration of the static seabed test. Compile from this checkout."""
import ctypes as ct
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import numpy as np

SOURCE=Path(__file__).with_suffix('.c')


def compile_rays():
    with TemporaryDirectory() as work:
        out=Path(work)/('ray.dll' if os.name=='nt' else 'ray.so')
        if os.name=='nt':
            base=Path(os.environ['ProgramFiles'])/'Microsoft Visual Studio'
            options=sorted(base.glob('*/*/VC/Tools/MSVC/*/bin/Hostx64/x64/cl.exe'))
            if not options:
                raise RuntimeError('Missing MSVC x64')
            # No C runtime or SDK required. Only three bounded integer grid traversals.
            compiler=options[-1]
            env=dict(os.environ,PATH=str(compiler.parent)+os.pathsep+os.environ['PATH'])
            cmd=[str(compiler),'/nologo','/LD','/O2','/Zl','/fp:strict',
                str(SOURCE),'/Fe:'+str(out),'/link','/nodefaultlib','/NOENTRY']
            subprocess.run(cmd,cwd=work,env=env,check=True)
            # Load the image in memory, keeping a private temp directory on
            # systems where a mapped DLL cannot be unlinked until process exit.
            import atexit
            import _ctypes
            import tempfile
            folder=tempfile.mkdtemp(prefix='lagun-rays-')
            binary=Path(folder)/out.name
            shutil.copyfile(out,binary)
            library=ct.CDLL(str(binary))
            @atexit.register
            def release():
                _ctypes.FreeLibrary(library._handle)
                binary.unlink(missing_ok=True)
                Path(folder).rmdir()
        else:
            subprocess.run(['cc','-O3','-shared','-fPIC','-ffp-contract=off',str(SOURCE),
                            '-o',str(out),'-lm'],check=True)
            library=ct.CDLL(str(out))
    test=library.clear_ray
    test.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_double]*7
    test.restype=ct.c_int
    return test


def enable(pool,test):
    from .wild import Wild
    if not isinstance(pool,Wild):
        raise ValueError('Expected a static physics branch')
    grid=np.require(pool.bed,dtype=np.int32,requirements=['C','A'])
    if grid.shape!=(pool.height,pool.width):
        raise ValueError('Seabed shape mismatch')
    ptr=grid.ctypes.data
    def clear_path(x,y,z,dx,dy,dz,margin=.03):
        result=test(ptr,grid.shape[1],grid.shape[0],x,y,z,dx,dy,dz,margin)
        return bool(result) if result>=0 else Wild.clear_path(pool,x,y,z,dx,dy,dz,margin)
    pool.clear_path=clear_path


def check():
    from random import Random
    from time import monotonic
    from .world import pack,load
    from .journal import LOCAL,restore
    from .wild import Wild
    test=compile_rays()
    rng=Random(7331)
    p=Wild.__new__(Wild)
    p.width,p.height=300,180
    p.bed=[[rng.randint(700,3000) for _ in range(300)] for _ in range(180)]
    normal=p.clear_path
    enable(p,test)
    for _ in range(25000):
        x,y=rng.random()*300,rng.random()*180
        dx,dy=rng.uniform(-22,22),rng.uniform(-22,22)
        args=(x,y,rng.uniform(.45,27.),dx,dy,rng.uniform(-12.,12.))
        assert p.clear_path(*args)==normal(*args)
    print('25000 ray tests OK',flush=True)
    from .overhead import catalog
    chain=catalog('fresh')
    for file,t in [(chain[0][2],0)]+[(f,1000) for f in LOCAL.glob('V-Wild-*-evolved-*-0-2000.sqlite')]:
        raw=pack(restore(file,t))
        results=[]
        for fast in (False,True):
            r=load(raw)
            if fast:
                enable(r.w.pools[0],test)
            start=monotonic()
            r.advance(6)
            print(file.stem,fast,round((monotonic()-start)/6,4),flush=True)
            results.append(pack(r))
        assert results[0]==results[1]


if __name__=='__main__':
    check()
