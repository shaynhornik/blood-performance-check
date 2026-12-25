"""Keeps other work on the machine out of the timings. /proc/stat covers the whole WSL2 machine, so this
also sees a second Linux installed beside ours, whose programs `ps` cannot show.
    q = Quiet(); q.wait()               before a round: sleeps until the machine is quiet
    q.start(); ...round...; q.outside() busy threads during the round that were not our own children
A round is judged by this number alone, never by its times."""
import os, resource, sys, time
HZ = os.sysconf("SC_CLK_TCK")
def busy():
    f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    return (sum(f[:3]) + sum(f[5:8])) / HZ
def mine():
    c, s = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    return c.ru_utime + c.ru_stime + s.ru_utime + s.ru_stime
class Quiet:
    def __init__(self, limit=2.0, longest=7200): self.limit, self.longest, self.waited = limit, longest, 0.0
    def wait(self):
        t0, said = time.time(), False
        while True:
            b, t = busy(), time.time(); time.sleep(0.4); now = (busy() - b) / (time.time() - t)
            if now < self.limit: break
            if not said: print(f"  waiting, {now:.1f} threads busy with other work, {time.strftime('%T')}", flush=True); said = True
            if time.time() - t0 > self.longest: sys.exit("gave up: the machine stayed busy")
            time.sleep(15)
        if said: self.waited += time.time() - t0; print(f"  quiet again {time.strftime('%T')}", flush=True)
    def start(self): self.b, self.m, self.t = busy(), mine(), time.time()
    def outside(self): return max(0.0, (busy() - self.b - (mine() - self.m)) / max(time.time() - self.t, 1e-3))
