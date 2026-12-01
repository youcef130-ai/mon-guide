# -*- coding: utf-8 -*-
import subprocess
old = ["TikTokAutoPost","TikTokAutoPost2","TikTokAutoPost3","SocialDailyPost"]
for t in old:
    subprocess.run(["schtasks","/delete","/tn",t,"/f"], capture_output=True)
times = ["00:00","02:30","05:00","07:30","10:00","12:30","15:00","17:30","20:00","22:30"]
for i, tm in enumerate(times):
    script = "auto_post.py" if i % 2 == 0 else "auto_video.py"
    tr = f"python C:\\Users\\PC\\affiliate-site\\{script}"
    subprocess.run(["schtasks","/create","/tn",f"LGSPost{i}","/tr",tr,"/sc","DAILY","/st",tm,"/f"],
                   capture_output=True)
    print(f"LGSPost{i} {tm} -> {script}")
print("Taches planifiees.")