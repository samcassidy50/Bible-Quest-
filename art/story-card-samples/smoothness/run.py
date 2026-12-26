import sys, importlib; from sc.glass import framed
from concurrent.futures import ProcessPoolExecutor
C=['scenes.gen_001','scenes.gen_002','options.gen_003_c','options.gen_004_c','options.gen_005_c']
def job(i):
    w=importlib.import_module('sc.'+C[i]).scene()
    for s in sys.argv[2].split(','): framed(w,s).save(f'{sys.argv[1]}/{s}-{i+1}.png')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: list(p.map(job,range(5)))
