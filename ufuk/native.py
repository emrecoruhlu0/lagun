"""Optional Rust kernel for the spiking networks. circuits.py stays the reference.

    python -X utf8 -m ufuk.native        derle ve hızlı bir karşılaştırma yap

accelerate() switches the current process to the kernel. Results are identical,
bit for bit. Compiled files live in ufuk/journal/native and are not versioned.
"""
import ctypes as ct
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from . import circuits
from .journal import LOCAL, sha

SOURCE = Path(__file__).with_name('circuits.rs')
FOLDER = LOCAL / 'native'
COMMAND = ('--edition', '2021', '--crate-type', 'cdylib', '-O', '-C', 'panic=abort')
SIZES = ('size', 'inputs', 'end', 'edges', 'hidden', 'rounds', 'quiet')
# Kernel name -> attribute of CircuitCells.
FIXED = dict(src='src', dst='dst', ids='ids', delay='delay', weights='weights', rate='rate', lo='lo', hi='hi',
             recurrent='recurrent', genes='genes', gain='regional_gain', leak='regional_leak')
STATE = ('delta', 'eligible', 'slow', 'streak', 'cut', 'silent', 'pre_trace', 'post_trace', 'voltage',
         'adapt', 'fired', 'history', 'tone')
POINTERS = ('src', 'dst', 'ids', 'sender', 'delay', 'weights', 'rate', 'lo', 'hi', 'recurrent', 'genes',
            'gain', 'leak', *STATE, 'counts', 'used', 'out', 'motor')
FIELDS = [(k, ct.c_size_t) for k in SIZES] + [('noise', ct.c_double)] + [(k, ct.c_void_p) for k in POINTERS]
# Replacing any of these arrays, or a different round count, needs new addresses.
WATCHED = tuple(dict.fromkeys((*FIXED.values(), *STATE)))
OUTPUTS = 5


class Cell(ct.Structure):
    _fields_ = FIELDS


def identity():
    """Source and build options. Recorded with each accelerated run."""
    return sha(SOURCE.read_bytes().replace(b'\r\n', b'\n') + ' '.join(COMMAND).encode())


def build():
    """Compile once per source version. Parallel workers may race harmlessly."""
    suffix = '.dll' if os.name == 'nt' else '.so'
    target = FOLDER / (identity()[:16] + suffix)
    if target.is_file():
        return target
    compiler = shutil.which('rustc')
    if compiler is None:
        raise RuntimeError('rustc bulunamadı. Hızlı yol olmadan çalıştır veya Rust kur.')
    FOLDER.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=FOLDER) as work:
        out = Path(work) / ('kernel' + suffix)
        subprocess.run([compiler, *COMMAND, '--crate-name', 'circuits', str(SOURCE), '-o', str(out)],
                       check=True, cwd=work)
        try:
            os.replace(out, target)
        except PermissionError:
            if not target.is_file():  # another worker finished first and uses it
                raise
    return target


class Kernel:
    def __init__(self, file):
        # PyDLL keeps the interpreter lock, tanh() calls back into Python.
        self.library = ct.PyDLL(str(file))
        self.motor = np.zeros(OUTPUTS)
        callback = ct.PYFUNCTYPE(None)
        self.library.run.argtypes = [ct.c_void_p, ct.c_void_p, callback]
        self.library.run.restype = ct.c_int
        self.library.feedback.argtypes = [ct.c_void_p, ct.c_double]
        self.library.feedback.restype = None
        self.tanh = callback(self.squash)

    def squash(self):
        np.tanh(self.motor, self.motor)

    def suits(self, cell):
        return type(cell) is circuits.CircuitCells and cell.stage == 8 and cell.end - cell.n == OUTPUTS

    def bind(self, cell, rounds):
        """Give the cell contiguous arrays of its own and keep their addresses."""
        sender = np.full(len(cell.src), -1, dtype=np.int64)
        sender[cell.axons] = cell.sender
        arrays = dict(sender=sender, counts=np.zeros(len(cell.ids)), used=np.zeros(len(cell.src), dtype=np.uint8),
                      out=np.zeros(OUTPUTS), motor=self.motor, x=np.zeros(cell.n))
        for name, attribute in FIXED.items():
            value = getattr(cell, attribute)
            kind = np.int64 if name in ('src', 'dst', 'ids', 'delay') else value.dtype
            arrays[name] = np.require(value, kind, ['C', 'A'])
        for name in STATE:
            arrays[name] = np.array(getattr(cell, name), order='C')
            setattr(cell, name, arrays[name])
        record = Cell(cell.size, cell.n, cell.end, len(cell.src), len(cell.ids), rounds, circuits.QUIET, 0.,
                      *[arrays[k].ctypes.data for k in POINTERS])
        held = [(k, getattr(cell, k)) for k in WATCHED]
        cell._bound = (record, ct.addressof(record), arrays, arrays['x'].ctypes.data, held)
        return cell._bound

    def bound(self, cell, rounds=None):
        b = cell._bound
        if b is not None and (rounds is None or b[0].rounds == rounds):
            own = cell.__dict__
            for name, array in b[4]:
                if own[name] is not array:
                    break
            else:
                return b
        return self.bind(cell, rounds if rounds is not None else b[0].rounds if b is not None else 1)

    def run(self, cell, inputs, rounds):
        record, address, arrays, x, _ = self.bound(cell, rounds)
        arrays['x'][:] = inputs
        record.noise = cell.noise
        if self.library.run(address, x, self.tanh):
            self.prune(cell, np.flatnonzero(arrays['used'] == 2))
        cell.count = int(arrays['counts'].sum())
        cell.cost = float(np.sum(arrays['counts'] * cell.genes[:, 5]))
        return arrays['out'].tolist()

    @staticmethod
    def prune(cell, ready):
        # The second half of CircuitCells.prune().
        active = ~cell.cut & (np.abs(cell.weights + cell.delta) > 0)
        keep = cell.routes(active)
        for j in ready:
            active[j] = False
            if cell.routes(active) == keep:
                cell.cut[j] = True
                cell.delta[j] = cell.eligible[j] = cell.slow[j] = 0.
                cell.streak[j] = 0
            else:
                active[j] = True

    def feedback(self, cell, reward):
        self.library.feedback(self.bound(cell)[1], reward)


def accelerate():
    """Use the kernel in this process. Returns its identity for the record."""
    if circuits.KERNEL is None:
        circuits.KERNEL = Kernel(build())
    return dict(kernel='rust', source=identity())


def main():
    from time import perf_counter
    from .journal import ARCHIVES, observation, readonly, restore
    file = ARCHIVES / 'V-Abl-full-Straits-162011-160000-162000.sqlite'
    accelerate()
    r = restore(file, 161000)
    previous = {a.id for a in r.w.pools[0].prey}
    start = perf_counter()
    db = readonly(file)
    for t, digest in db.execute('select t,digest from steps where t>161000 and t<=161050 order by t').fetchall():
        r.advance(1)
        previous, row = observation(r, previous)
        if row[-1] != digest:
            raise SystemExit(f'Fark var: {t}')
    db.close()
    print(f'50 adım arşivle aynı, adım başına {20 * (perf_counter() - start):.0f} ms')


if __name__ == '__main__':
    main()
