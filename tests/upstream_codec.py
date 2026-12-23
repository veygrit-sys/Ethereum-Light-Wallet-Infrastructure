"""Bounded synthetic checks against the pinned upstream Python implementation."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("pinned_codec",sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
cases = 0
for x in (b'',b'\x00',b'\x7f',b'\x80',b'a'*55,b'a'*56,b'a'*256,(b'a',(b'b',b''))):
    assert m.unrlp(m.rlp(x)) == x
    cases += 1
old = m.rlp([b'a'*32,b'b'*32]+[b'']*15)
new = m.rlp([b'c'*32,b'b'*32]+[b'']*15)
token = m.differences(new,[old],True)
assert token[0] == 1 and len(token) < len(new) and m.restore(token,old) == new
cases += 1
assert m.differences(old,[old],True) == b'' and m.restore(b'',old) == old
cases += 1
for bad, cache in ((b'',None),(b'\x01\x00\x00\x00\x00',old),(token[:-1],old),(token,None)):
    try: m.restore(bad,cache)
    except ValueError: cases += 1
    else: raise AssertionError("invalid restore accepted")
print(cases)
