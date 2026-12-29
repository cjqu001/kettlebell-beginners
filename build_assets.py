from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import math

ROOT=Path(__file__).parent
BG='#f3f0e8'; INK='#142624'; MUTED='#4b625d'; GREEN='#235c4c'; MINT='#d5e4d3'; ACC='#d46e45'; WHITE='#ffffff'; LINE='#bccdc3'
FONT=Path('C:/Windows/Fonts')
def font(s,b=False): return ImageFont.truetype(str(FONT/('arialbd.ttf' if b else 'arial.ttf')),s)
def txt(d,xy,t,size=26,fill=INK,b=False): d.text(xy,t,font=font(size,b),fill=fill)
def wrap(d,t,sz,w,b=False):
    out=[]; line=''
    for word in t.split():
        nxt=(line+' '+word).strip()
        if line and d.textlength(nxt,font=font(sz,b))>w: out.append(line);line=word
        else: line=nxt
    return out+[line] if line else out
def para(d,x,y,t,sz=25,w=550,fill=MUTED,b=False,gap=8):
    for line in wrap(d,t,sz,w,b): txt(d,(x,y),line,sz,fill,b);y+=sz+gap
    return y
def box(d,xy,fill=WHITE,outline=None,r=20): d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=2)
def base(title,sub,num):
    im=Image.new('RGB',(1280,720),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,17,720),fill=GREEN)
    txt(d,(56,35),'KETTLEBELL FOUNDATIONS',20,GREEN,True)
    txt(d,(56,75),title,47,INK,True)
    if sub: para(d,56,136,sub,25,1160)
    d.line((56,676,1225,676),fill=LINE,width=2); txt(d,(56,686),'Beginner manual  /  Technique before load',18,MUTED); txt(d,(1164,686),f'{num:02d}',18,MUTED,True)
    return im,d
def line(d,p,q,c=GREEN,w=16): d.line([p,q],fill=c,width=w); r=w//2; d.ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),fill=c)
def bell(d,x,y,s=1):
    r=24*s; d.ellipse((x-r,y-r,x+r,y+r),fill=ACC); d.arc((x-r*.74,y-r*1.83,x+r*.74,y-r*.15),180,360,fill=ACC,width=max(3,int(8*s)))
def arrow(d,p,q,c=ACC,w=5):
    d.line([p,q],fill=c,width=w); a=math.atan2(q[1]-p[1],q[0]-p[0]); L=15; d.polygon([q,(q[0]-L*math.cos(a-.5),q[1]-L*math.sin(a-.5)),(q[0]-L*math.cos(a+.5),q[1]-L*math.sin(a+.5))],fill=c)
def person(d,offset,pts,bells=(),extra=()):
    ox,oy=offset; P=lambda k:(ox+pts[k][0],oy+pts[k][1]);
    for a,b in [('hip','shoulder'),('hip','knee'),('knee','ankle'),('shoulder','elbow'),('elbow','hand')]: line(d,P(a),P(b))
    # second leg, where visible
    if 'knee2' in pts:
        line(d,P('hip'),P('knee2'),MUTED,10);line(d,P('knee2'),P('ankle2'),MUTED,10)
    h=P('head'); d.ellipse((h[0]-19,h[1]-19,h[0]+19,h[1]+19),fill=GREEN)
    ankle=P('ankle'); d.line((ankle[0]-8,ankle[1]+6,ankle[0]+27,ankle[1]+6),fill=GREEN,width=12)
    for x,y,s in bells: bell(d,ox+x,oy+y,s)
    for p,q in extra: arrow(d,(ox+p[0],oy+p[1]),(ox+q[0],oy+q[1]))
def label(d,x,y,head,body,w=510):
    txt(d,(x,y),head,29,INK,True);return para(d,x,y+39,body,23,w)
def save(im,name): im.save(ROOT/'slides'/name,quality=82,optimize=True)

# 01 cover
im=Image.new('RGB',(1280,720),GREEN);d=ImageDraw.Draw(im)
d.rectangle((0,0,24,720),fill=ACC); txt(d,(64,60),'FOUNDATIONS SERIES',22,MINT,True)
txt(d,(64,151),'Kettlebell',96,WHITE,True);txt(d,(64,255),'Basics',96,WHITE,True)
para(d,68,400,'A practical primer on movement, mechanics, technique and your first four weeks of training.',33,680,MINT)
bell(d,1005,349,5.1);d.ellipse((870,480,1140,508),fill='#164639');txt(d,(68,637),'One bell. A repeatable plan.',26,WHITE,True);save(im,'01-start-here.jpg')

# 02 fundamentals
im,d=base('The bell changes the leverage','Control the offset weight. Learn each position before adding speed or load.',2)
for i,(h,b) in enumerate([('Grip','Wrap your fingers around the handle; keep the wrist stacked and comfortable.'),('Brace','Stack ribs over pelvis. Inhale before a rep, then breathe out through effort.'),('Load selection','Choose a weight you can lift smoothly with 2-4 clean reps left. Lighter for presses.'),('Safe setup','Clear space, flat shoes or stable footing, stable floor and an unobstructed path.')]):
    x=56+(i%2)*600;y=204+(i//2)*218;box(d,(x,y,x+565,y+190));d.ellipse((x+22,y+22,x+58,y+58),fill=MINT);txt(d,(x+32,y+25),str(i+1),22,GREEN,True);label(d,x+77,y+23,h,b,455)
save(im,'02-fundamentals.jpg')

# 03 pattern map
im,d=base('Train the full movement map','Upper body: horizontal and vertical. Lower body: squat, hinge and single-leg patterns.',3)
xs=[56,455,854]; widths=[370,370,370]
for x,w,h,items in zip(xs,widths,['UPPER BODY','LOWER BODY','TRUNK / CARRY'],[
    [('Horizontal push','Floor press'),('Horizontal pull','One-arm row'),('Vertical push','Strict press'),('Vertical pull','Band pulldown / assisted pull-up')],
    [('Vertical push','Goblet squat'),('Vertical pull','Deadlift / hinge'),('Fore-aft push pattern','Reverse lunge'),('Hip extension pattern','Glute bridge')],
    [('Anti-lateral flexion','Suitcase carry'),('Anti-rotation','One-arm row'),('Hip power (later)','Two-hand swing')]]):
    box(d,(x,195,x+w,644));txt(d,(x+22,215),h,22,GREEN,True)
    yy=257
    for a,b in items:
        txt(d,(x+22,yy),a,22,INK,True);yy=para(d,x+22,yy+31,b,23,w-45,MUTED)+15
save(im,'03-movement-map.jpg')

# 04 lower diagrams
im,d=base('Squat vs. hip hinge','Both extend the hips and knees; the squat emphasizes knee bend, the hinge emphasizes hips back.',4)
for x,h in [(56,'GOBLET SQUAT'),(662,'KETTLEBELL DEADLIFT')]: box(d,(x,198,x+562,641));txt(d,(x+24,217),h,25,GREEN,True)
stand={'hip':(125,141),'shoulder':(125,75),'head':(125,37),'knee':(127,211),'ankle':(127,275),'elbow':(150,102),'hand':(169,83)}
squat={'hip':(100,211),'shoulder':(137,143),'head':(145,103),'knee':(165,220),'ankle':(135,275),'elbow':(165,178),'hand':(176,150)}
hinge={'hip':(88,167),'shoulder':(154,116),'head':(183,94),'knee':(112,222),'ankle':(129,275),'elbow':(156,180),'hand':(151,242)}
dlstand={**stand,'elbow':(137,127),'hand':(140,185)}
person(d,(78,250),stand,[(185,91,.54)]);arrow(d,(310,346),(310,434));person(d,(325,250),squat,[(190,158,.54)])
person(d,(680,250),dlstand,[(140,204,.58)]);arrow(d,(914,350),(877,390));person(d,(934,250),hinge,[(151,262,.59)])
txt(d,(80,560),'Hips and knees bend together.',22,INK,True);para(d,80,592,'Keep heels planted; stand tall.',22,510)
txt(d,(686,560),'Push hips back; keep bell close.',22,INK,True);para(d,686,592,'Drive through the floor to stand.',22,510)
save(im,'04-lower-mechanics.jpg')

# 05 upper diagrams
im,d=base('Push and pull with control','Use the arm path and shoulder motion to classify the exercise, not the bell’s direction alone.',5)
cards=[(56,'FLOOR PRESS','Chest and triceps','Press away from chest.','Elbow gently contacts floor.'),(462,'ONE-ARM ROW','Back and elbow flexors','Pull elbow toward lower ribs.','Do not twist torso.'),(868,'STRICT PRESS','Deltoids and triceps','Press overhead without leg drive.','Keep ribs stacked.')]
for x,h,sub,a,b in cards:
    box(d,(x,198,x+356,643));txt(d,(x+20,216),h,23,GREEN,True);txt(d,(x+20,252),sub,21,MUTED)
    d.line((x+21,492,x+333,492),fill=LINE,width=2)
    para(d,x+20,511,a,23,316,INK,True);para(d,x+20,573,b,21,316,MUTED)
# floor press schematic, profile; bent knees, upper arm supported
x=56;d.line((x+30,470,x+324,470),fill=LINE,width=4)
line(d,(x+88,445),(x+190,445));d.ellipse((x+49,420,x+84,455),fill=GREEN);line(d,(x+190,445),(x+242,401));line(d,(x+242,401),(x+289,463));line(d,(x+111,445),(x+111,359));bell(d,x+111,338,.60);arrow(d,(x+145,428),(x+145,352))
# row
x=462;p={'hip':(94,150),'shoulder':(168,98),'head':(192,76),'knee':(122,196),'ankle':(128,232),'elbow':(109,111),'hand':(153,150)}
person(d,(x+12,256),p,[(153,168,.62)]);arrow(d,(x+192,432),(x+141,379))
# overhead
x=868;p={'hip':(146,137),'shoulder':(153,79),'head':(131,55),'knee':(147,176),'ankle':(147,208),'elbow':(164,47),'hand':(170,18)}
person(d,(x+16,282),p,[(170,26,.61)]);arrow(d,(x+245,411),(x+245,308))
save(im,'05-upper-mechanics.jpg')

# 06-07 workout slides
A=[('Goblet squat','2 x 6-8','Knee-dominant'),('KB deadlift','2 x 8-10','Hip hinge'),('1-arm floor press','2 x 6-8 / side','Horizontal push'),('Supported 1-arm row','2 x 8-10 / side','Horizontal pull'),('Suitcase carry','2 x 20-30 sec / side','Trunk')]
B=[('Reverse lunge','2 x 6 / side','Fore-aft leg pattern'),('KB glute bridge','2 x 8-10','Hip extension'),('1-arm strict press','2 x 5-8 / side','Vertical push'),('Band lat pulldown','2 x 8-12','Vertical pull'),('Suitcase carry','2 x 20-30 sec / side','Trunk')]
def workout_slide(title,sub,rows,num,name):
    im,d=base(title,sub,num);box(d,(56,198,1224,624));txt(d,(80,218),'EXERCISE',20,GREEN,True);txt(d,(660,218),'SETS x REPS',20,GREEN,True);txt(d,(972,218),'PATTERN',20,GREEN,True)
    for n,(e,r,p) in enumerate(rows):
        y=258+n*70
        if n%2==0: box(d,(72,y-3,1208,y+57),MINT,r=8)
        txt(d,(86,y+9),e,26,INK,True);txt(d,(660,y+9),r,25,INK);txt(d,(972,y+15),p,19,MUTED)
    txt(d,(82,628),'Rest 60-120 sec between work sets. Stop each set with 2-4 good reps left.',22,GREEN,True);save(im,name)
workout_slide('Workout A | Build the base','A full-body session with stable, slow strength exercises.',A,6,'06-workout-a.jpg')
workout_slide('Workout B | Balance the patterns','Use a band for true vertical pulling. No band? Use another row for now.',B,7,'07-workout-b.jpg')

# 08 progression
im,d=base('Progress only after clean reps','Train on nonconsecutive days. Aim for consistency, not exhaustion.',8)
data=[('WEEK 1','A / B','1-2 sets per exercise; learn setups.'),('WEEK 2','A / B','2 sets per exercise; repeat good reps.'),('WEEK 3','A / B / A','2 sets; use upper end of rep range if ready.'),('WEEK 4','B / A / B','2 sets; optionally add 1 set or a small load increase.')]
for j,(w,s,b) in enumerate(data):
    x=56+j*299;box(d,(x,220,x+273,541));txt(d,(x+22,244),w,22,GREEN,True);txt(d,(x+22,289),s,40,INK,True);para(d,x+22,355,b,26,228,MUTED)
box(d,(56,570,1224,643),GREEN);txt(d,(82,593),'Repeat the week if form, comfort or recovery is not consistent.',28,WHITE,True)
save(im,'08-progression.jpg')

# phone cards: high-readability vertical layout
def phone(letter,subtitle,rows,name):
    im=Image.new('RGB',(1080,1920),BG); d=ImageDraw.Draw(im);d.rectangle((0,0,1080,320),fill=GREEN)
    txt(d,(56,56),'KETTLEBELL FOUNDATIONS',31,MINT,True);txt(d,(56,120),'Workout '+letter,88,WHITE,True);para(d,60,236,subtitle,31,940,WHITE)
    y=360
    for i,(e,r,p) in enumerate(rows):
        box(d,(50,y,1030,y+208),WHITE);txt(d,(76,y+22),f'{i+1:02d}',31,ACC,True);txt(d,(155,y+16),e,43,INK,True);txt(d,(155,y+81),r,42,GREEN,True);txt(d,(155,y+145),p,29,MUTED);y+=227
    box(d,(50,1510,1030,1795),MINT);txt(d,(80,1542),'HOW TO TRAIN',34,GREEN,True)
    para(d,80,1600,'Warm up 5-8 min. Rest 60-120 sec. Finish sets with 2-4 clean reps left. Alternate A and B on nonconsecutive days.',35,910,INK)
    if letter=='B': para(d,80,1815,'No band? Use supported rows instead.',28,930,MUTED,True)
    else: para(d,80,1815,'Choose a manageable bell; never rush reps.',28,930,MUTED,True)
    im.save(ROOT/'phone'/name,quality=84,optimize=True)
phone('A','Squat, hinge, horizontal push and pull',A,'workout-a-phone.jpg');phone('B','Lunge, hip extension, vertical push and pull',B,'workout-b-phone.jpg')

# PDF is the same slide sequence, exported from the reviewed images.
pdf=ROOT/'downloads'/'kettlebell-foundations.pdf';c=canvas.Canvas(str(pdf),pagesize=(960,540));c.setTitle('Kettlebell Foundations - Beginner manual')
for p in sorted((ROOT/'slides').glob('*.jpg')): c.drawImage(ImageReader(str(p)),0,0,960,540);c.showPage()
c.save()
print('Built',len(list((ROOT/'slides').glob('*.jpg'))),'slides, 2 phone cards and PDF')
