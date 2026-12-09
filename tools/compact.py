import json,sys,subprocess,os
"""필요한 구간만 잘라 붙여서 작은 원본을 만들고, 자막·카드 시간을 새 파일 기준으로 바꿔요.
Cut only the used segments (+0.3s padding) into one small source and remap all times.
사용법: python3 tools/compact.py build/config.json"""
c=json.load(open(sys.argv[1])); name=os.path.splitext(os.path.basename(sys.argv[1]))[0]
segs=c['segments']; P=0.3; parts=[]; newsegs=[]; acc=0; mp=[]
os.makedirs('build/cut',exist_ok=True)
for i,(a,b) in enumerate(segs):
    s=max(0,a-P); e=b+P; f=f'build/cut/{name}_{i}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{s:.3f}','-i',c['src'],'-t',f'{e-s:.3f}','-vf','scale=1080:-2,fps=30','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k','-ar','48000',f],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    parts.append(f); mp.append((a,b,s,acc)); newsegs.append([round(acc+(a-s),3),round(acc+(b-s),3)]); acc+=d
lst=f'build/cut/{name}.txt'; open(lst,'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
out=f'build/cut/{name}_src.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',out],check=True)
def m(t):
    for a,b,s,ac in mp:
        if a<=t<=b: return round(ac+(t-s),3)
    for a,b,s,ac in mp:
        if a-0.06<=t<=b+0.35: return round(ac+(t-s),3)
    raise Exception(('unmapped',t))
for x in c['subs']: x['s'],x['e']=m(x['s']),m(x['e'])
for x in c['terms']: x['t']=m(x['t'])
c['segments']=newsegs; c['src']=out
json.dump(c,open(sys.argv[1],'w'),ensure_ascii=False,indent=1); print('compact',name,round(acc,2))
