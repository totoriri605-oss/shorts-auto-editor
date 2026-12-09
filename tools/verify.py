"""검증 / Verify
1) 자막이 뜨는 순간 0.5초 동안의 평균 음량을 재서, 너무 조용하면(-35dB 미만) 자막이 어긋난 걸로 표시
2) 영상·소리 길이가 같은지 출력
사용법: python3 tools/verify.py build/config.json out.mp4"""
import json,subprocess,re,sys
c=json.load(open(sys.argv[1])); vid=sys.argv[2]; segs=c['segments']
def out(t):
    acc=0
    for a,b in segs:
        if a-0.05<=t<=b+0.3: return acc+t-a
        acc+=b-a
bad=0
for s in c['subs']:
    o=out(s['s'])
    r=subprocess.run(['ffmpeg','-v','info','-ss',f'{o:.2f}','-t','0.5','-i',vid,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    m=float(re.search(r'mean_volume: (\S+)',r).group(1))
    flag='' if m>-35 else '  <<< 조용함'
    if flag: bad+=1
    print(f'{o:6.2f} {m:6.1f} {s["ko"].replace(chr(10)," / ")}{flag}')
d=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,duration','-of','compact',vid],capture_output=True,text=True).stdout
print(d.strip()); print('어긋난 자막 수 (BAD):',bad); sys.exit(1 if bad else 0)
