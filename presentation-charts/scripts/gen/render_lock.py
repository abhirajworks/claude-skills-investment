"""src/gen/render_lock.py - one PowerPoint render at a time across every builder process.

PowerPoint COM is a single process: two Presentations.Open/Export calls from two builders would interleave, and a
Quit from one would kill the other's render. Every render goes through RenderLock (PROTO/gen/render.lock):

    with RenderLock(owner='marimekko', timeout=90):
        ... render ...

* acquire = atomic create (O_CREAT | O_EXCL) of the lock file holding {pid, owner, host, t}.
* wait: poll every 0.5 s up to `timeout` s, then raise LockBusy (picture_test exits 3: "render busy, run the render
  phase again"). Waiting is bounded so no tool call runs past 2 minutes.
* stale recovery: the lock is broken when its holder pid is no longer alive (same host) or when it is older than
  `stale` s (default 240 s, longer than the longest allowed render, 100 s). Breaking is an atomic rename to a unique
  name, so two waiters can never both break and both acquire.
* release: delete the file only if it still holds our token.
Status: python src/gen/render_lock.py  (prints the current holder, if any)
"""
import os, sys, json, time, socket, uuid, ctypes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from paths import PROTO  # noqa: E402

LOCK = os.path.join(PROTO, 'gen', 'render.lock')


class LockBusy(RuntimeError):
    pass


def pid_alive(pid):
    if not pid:
        return False
    if os.name == 'nt':
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, int(pid))      # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259             # STILL_ACTIVE
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def read_lock(path=LOCK):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


class RenderLock:
    def __init__(self, owner='?', timeout=90.0, stale=240.0, path=LOCK, poll=0.5):
        self.owner, self.timeout, self.stale, self.path, self.poll = owner, timeout, stale, path, poll
        self.token = uuid.uuid4().hex
        self.waited = 0.0

    def _try_create(self):
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return False
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(dict(pid=os.getpid(), owner=self.owner, host=socket.gethostname(), t=time.time(), token=self.token), f)
        return True

    def _break_if_stale(self):
        d = read_lock(self.path)
        try:
            age = time.time() - os.path.getmtime(self.path)
        except OSError:
            return
        dead = d is not None and d.get('host') == socket.gethostname() and not pid_alive(d.get('pid'))
        unreadable_old = d is None and age > 5
        if dead or age > self.stale or unreadable_old:
            try:
                tmp = self.path + '.stale.' + uuid.uuid4().hex
                os.rename(self.path, tmp)
                os.remove(tmp)
                print('render_lock: broke stale lock %s (age %.0f s, holder %s)' % (self.path, age, d), file=sys.stderr)
            except OSError:
                pass

    def acquire(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        t0 = time.time()
        while True:
            if self._try_create():
                self.waited = time.time() - t0
                return self
            self._break_if_stale()
            if time.time() - t0 > self.timeout:
                raise LockBusy('render lock held by %s for %.0f s' % (read_lock(self.path), time.time() - t0))
            time.sleep(self.poll)

    def release(self):
        d = read_lock(self.path)
        if d and d.get('token') == self.token:
            try:
                os.remove(self.path)
            except OSError:
                pass

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *a):
        self.release()


if __name__ == '__main__':
    d = read_lock()
    if not d:
        print('free:', LOCK)
    else:
        print('held:', d, 'age %.0f s' % (time.time() - d.get('t', time.time())), 'alive' if pid_alive(d.get('pid')) else 'DEAD')
