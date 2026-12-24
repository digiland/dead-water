import re,sys
for f in sys.argv[1:]:
    for who in('her','him'):
        r=[(int(m[2]),int(m[4])) for l in open(f) if (m:=re.search(who+r' elbow (.*?) moved (\d+)cm \| hand (.*?) moved (\d+)cm',l))]
        print(f,who,'elbow cm/frame',[x[0] for x in r],'hand',[x[1] for x in r])
