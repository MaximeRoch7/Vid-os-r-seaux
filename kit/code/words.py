import sys, json
from pywhispercpp.model import Model
m=Model('/home/claude/jour3/ggml-small-q8_0.bin',print_progress=False,print_realtime=False)
segs=m.transcribe(sys.argv[1],language='fr',token_timestamps=True,max_len=1,split_on_word=True,
  initial_prompt=sys.argv[3] if len(sys.argv)>3 else '')
out=[{'t0':s.t0/100,'t1':s.t1/100,'w':s.text.strip()} for s in segs if s.text.strip()]
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
print(' '.join(f"{o['w']}[{o['t0']:.1f}]" for o in out))
