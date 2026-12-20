"""Run from repo root on Linux. Pass path to a candidate Bob binary as argv[1]."""
import json,sys,time,re,statistics,subprocess,tempfile,pathlib
exe=sys.argv[1] if len(sys.argv)>1 else 'dist/bob-linux-x86_64'
out={'binary':subprocess.check_output([exe,'version'],text=True).strip(),'cases':{}}
with tempfile.TemporaryDirectory() as tmp:
 for case in ['bench/atlas/grove.pipe','examples/bicycle.pipe','examples/emissive_lights.pipe']:
  records=[]
  for run in range(6):
   t=time.monotonic()
   result=subprocess.run([exe,'eval','--preview','--render',tmp+'/preview.png',case],capture_output=True,text=True,check=True)
   wall=round((time.monotonic()-t)*1000,2)
   log=result.stdout+result.stderr
   line=next(s for s in log.splitlines() if s.startswith('render ') and 'bvh=' in s)
   v={k:float(a) for k,a in re.findall(r'(tris|threads|spp|bvh|trace|denoise)=([.\d]+)',line)}
   if run: records.append(dict(v,wall=wall))
  out['cases'][case]={'median_ms_except_counts':{k:statistics.median(r[k] for r in records) for k in records[0]},'samples':records}
print(json.dumps(out,indent=2))
