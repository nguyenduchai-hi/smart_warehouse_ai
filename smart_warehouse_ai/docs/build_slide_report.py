"""Build the editable 16:9 ODP report (standard-library only).
Run from any directory: python docs/build_slide_report.py.
Export to PDF with LibreOffice Impress. Charts and grids are editable shapes.
"""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from xml.sax.saxutils import escape
import json, sys, math
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from core.environment import MAPS
from core.runner import run_episode, load_agent

DATA=json.loads((ROOT/'results/comparison/summary.json').read_text())
R=DATA['summaries']
BFS=load_agent(ROOT/'agent_baseline.py'); VI=load_agent(ROOT/'agent.py')
INK='#142C40'; TEAL='#087F8C'; SLATE='#61768D'; MUTED='#4C6577'; PALE='#E8F3F2'; BG='#F7FAFC'; WHITE='#FFFFFF'; GRID='#DCE7EB'; DARK='#0D2535'; ORANGE='#C66A38'; BLUE='#D7E7EF'
W=33.87; H=19.05
P=[]; G=[]; STYLES={}; GSTYLES={}; pages=[]
FONT='Liberation Sans'
def require(cond,msg):
    if not cond: raise ValueError(msg)
def cm(v): return f'{v:.3f}cm'
def sty(sz,color,bold=False,align='start',italic=False):
    key=(sz,color,bold,align,italic)
    if key not in STYLES:
        n='P'+str(len(STYLES));STYLES[key]=n
        P.append(f'<style:style style:name="{n}" style:family="paragraph"><style:paragraph-properties fo:text-align="{align}" fo:margin="0cm" fo:line-height="115%"/><style:text-properties style:font-name="MainFont" fo:font-family="{FONT}" fo:font-size="{sz}pt" fo:color="{color}" fo:font-weight="{"bold" if bold else "normal"}" fo:font-style="{"italic" if italic else "normal"}"/></style:style>')
    return STYLES[key]
def gs(fill=None,stroke=None,width=0.035):
    key=(fill,stroke,width)
    if key not in GSTYLES:
        n='G'+str(len(GSTYLES));GSTYLES[key]=n
        attrs=f'draw:fill="{"solid" if fill else "none"}"'+(f' draw:fill-color="{fill}"' if fill else '')+f' draw:stroke="{"solid" if stroke else "none"}"'+(f' svg:stroke-color="{stroke}" svg:stroke-width="{cm(width)}"' if stroke else '')
        G.append(f'<style:style style:name="{n}" style:family="graphic"><style:graphic-properties {attrs} draw:textarea-vertical-align="top" draw:auto-grow-height="false" draw:auto-grow-width="false" fo:padding="0cm"/></style:style>')
    return GSTYLES[key]
def esc(s): return escape(str(s))
def pos(x,y,w,h):
    require(x>=-0.01 and y>=-0.01 and x+w<=W+.02 and y+h<=H+.02,f'out of bounds {x,y,w,h}')
    return f'svg:x="{cm(x)}" svg:y="{cm(y)}" svg:width="{cm(w)}" svg:height="{cm(h)}"'
def rect(x,y,w,h,fill,stroke=None):
    return f'<draw:rect draw:style-name="{gs(fill,stroke)}" {pos(x,y,w,h)}/>'
def circ(x,y,d,fill,stroke=None):
    return f'<draw:ellipse draw:style-name="{gs(fill,stroke)}" {pos(x,y,d,d)}/>'
def line(x1,y1,x2,y2,col=GRID,width=.035):
    return f'<draw:line draw:style-name="{gs(None,col,width)}" svg:x1="{cm(x1)}" svg:y1="{cm(y1)}" svg:x2="{cm(x2)}" svg:y2="{cm(y2)}"/>'
def text(x,y,w,h,s,sz=18,color=INK,bold=False,align='start',italic=False):
    st=sty(sz,color,bold,align,italic)
    paras=''.join(f'<text:p text:style-name="{st}">{esc(t)}</text:p>' for t in str(s).split('\n'))
    return f'<draw:frame draw:style-name="{gs()}" {pos(x,y,w,h)}><draw:text-box>{paras}</draw:text-box></draw:frame>'
def add(body): pages[-1].append(body)
def T(x,y,w,h,s,sz=18,color=INK,bold=False,align='start',italic=False): add(text(x,y,w,h,s,sz,color,bold,align,italic))
def Q(x,y,w,h,c,stroke=None): add(rect(x,y,w,h,c,stroke))
def L(x1,y1,x2,y2,c=GRID,width=.035): add(line(x1,y1,x2,y2,c,width))
def C(x,y,d,c,stroke=None): add(circ(x,y,d,c,stroke))
def start(title=None,sub=None,source='Nguồn: đề bài INT3401 và mã nguồn nhóm 21',section=None):
    pages.append([])
    Q(0,0,W,H,BG)
    if title:
        Q(0,0,.25,H,TEAL)
        T(1.25,.68,31.2,1.33,title,30,INK,True)
        if sub:T(1.28,2.06,31,1.05,sub,17,MUTED)
        L(1.25,17.91,32.6,17.91)
        T(1.25,18.16,29.8,.55,source,10,MUTED,False,italic=True)
        T(31.0,18.1,1.55,.62,f'{len(pages):02}',12,TEAL,True,'end')
def heading(x,y,w,s): T(x,y,w,.9,s,20,INK,True);L(x,y+1.0,x+w,y+1.0,GRID)
def pnl(x,y,w,h,title,body,accent=TEAL):
    Q(x,y,w,.13,accent);T(x,y+.40,w,.95,title,22,INK,True)
    T(x,y+1.47,w,h-1.47,body,18,MUTED)
def value(x,y,w,n,label,color=TEAL):
    T(x,y,w,2.2,n,46,color,True)
    T(x,y+2.35,w,2.0,label,18,INK,True)
def map_grid(grid,x,y,cell,visits=None,last=None,path=None):
    visits=visits or {}
    for r,row in enumerate(grid):
        for c,ch in enumerate(row):
            n=visits.get((r,c),0)
            fill={'#':DARK,'S':'#C6E8EB','P':'#FFD9A8','G':'#CBE9D8'}.get(ch,WHITE)
            if ch=='.' and n:
                fill=('#C1DFE4' if n<3 else '#78B9C0' if n<8 else '#2B929C')
            Q(x+c*cell,y+r*cell,cell,cell,fill,GRID)
            if ch in 'SPG':
                T(x+c*cell,y+r*cell+cell*.12,cell,cell*.75,ch,16 if cell>=.85 else 11,INK,True,'center')
            elif last==(r,c):
                T(x+c*cell,y+r*cell+cell*.10,cell,cell*.8,'E',15,INK,True,'center')
    if path:
        for r,c in path:
            if grid[r][c] != '.': continue
            C(x+c*cell+cell*.4,y+r*cell+cell*.40,cell*.2,TEAL)
def legend(x,y):
    for i,(k,t,col) in enumerate([('S','Xuất phát','#C6E8EB'),('P','Nhận hàng','#FFD9A8'),('G','Giao hàng','#CBE9D8'),('#','Vật cản',DARK)]):
        xx=x+(i%2)*4.6;yy=y+(i//2)*.88
        Q(xx,yy,.64,.62,col);T(xx+.83,yy,3.6,.7,t,14,INK)
def r(p,alg):return next(x for x in R if x['slip_probability']==p and x['algorithm']==alg)
def fmt(v,n=2):return f'{v:.{n}f}'.replace('.',',') if v is not None else '—'
def celltext(x,y,w,h,s,sz=16,b=False,c=INK,align='start'):
    T(x+.12,y+.22,w-.24,h-.26,s,sz,c,b,align)
def table(x,y,widths,headers,rows,rowh=1.35,fs=17):
    w=sum(widths);Q(x,y,w,rowh,DARK)
    xx=x
    for i,(cw,hd) in enumerate(zip(widths,headers)):celltext(xx,y,cw,rowh,hd,fs,True,WHITE,'start' if i==0 else 'center');xx+=cw
    for j,row in enumerate(rows):
        yy=y+(j+1)*rowh; Q(x,yy,w,rowh,WHITE if j%2==0 else '#EDF4F6')
        xx=x
        for i,(cw,v) in enumerate(zip(widths,row)):
            celltext(xx,yy,cw,rowh,v,fs,i==0,INK,'start' if i==0 else 'center');xx+=cw
        L(x,yy+rowh,x+w,yy+rowh,GRID,.02)
def chart(x,y,w,h,metric,title,lo,hi,ticks,scale=1):
    T(x,y,w,.9,title,19,INK,True)
    left=x+1.75;right=x+w-.75;top=y+1.7;bottom=y+h-1.85
    ps=DATA['slips']
    def xy(p,v):return(left+(right-left)*p/.8,bottom-(bottom-top)*(v-lo)/(hi-lo))
    for v in ticks:
        _,yy=xy(0,v);L(left,yy,right,yy,GRID,.025);T(x,yy-.26,1.55,.6,f'{v:g}'+('%' if metric=='success_rate' else ''),12,MUTED,False,'end')
    for p in ps:
        xx,_=xy(p,lo);T(xx-.55,bottom+.25,1.1,.6,f'{p:.0%}',12,MUTED,False,'center')
    for alg,color in [('BFS',SLATE),('Value Iteration',TEAL)]:
        xyv=[xy(p,r(p,alg)[metric]*scale) for p in ps]
        for a,b in zip(xyv,xyv[1:]):L(*a,*b,color,.11)
        for xx,yy in xyv:C(xx-.105,yy-.105,.21,color)
    L(x+1.9,y+h-.42,x+2.9,y+h-.42,SLATE,.12);T(x+3.1,y+h-.74,2.8,.7,'BFS',13,INK)
    L(x+6.0,y+h-.42,x+7.0,y+h-.42,TEAL,.12);T(x+7.2,y+h-.74,5,.7,'Value Iteration',13,INK)
# 1 cover
start()
Q(0,0,W,H,DARK);Q(19.9,0,W-19.9,H,'#113849')
T(1.6,1.4,17.6,.95,'ĐẠI HỌC CÔNG NGHỆ, ĐHQGHN',17,'#9CD8D5',True)
T(1.6,3.5,17.4,6.05,'SMART\nWAREHOUSE\nAI CHALLENGE',42,WHITE,True)
L(1.6,10.25,17.8,10.25,'#3B6B74',.055)
T(1.6,10.65,16.5,2.2,'Tối ưu robot vận chuyển hàng\nBFS và Value Iteration hữu hạn',24,'#B6DFDF')
T(1.6,14.25,17.5,3.0,'Nhóm 21    |    INT3401 7\nNguyễn Đức Hải   •   Lê Mậu Nam\nHoàng Trung Kiên',18,WHITE)
T(1.6,17.62,17,.8,'Tháng 12 năm 2026',14,'#B6DFDF',False,italic=True)
# Native illustration of warehouse cells (schematic actual A)
map_grid(MAPS['warehouse_a'],21.15,4.0,1.42)
T(21.15,2.1,11.36,1.3,'Robot trong GridWorld',22,'#E0F4F2',True,'center')
T(21.15,16.0,11.36,1.0,'S: xuất phát   P: nhận hàng   G: giao hàng',14,'#D1E8E8',False,'center')
# 2
start('Bài toán: robot phải nhận hàng rồi giao hàng','Robot chỉ quan sát trạng thái hiện tại và bản đồ, tối đa 100 bước')
map_grid(MAPS['warehouse_a'],2.0,3.75,1.48);legend(2.0,16.0)
pnl(16.0,4.0,15.6,4.0,'Nhiệm vụ','Xuất phát tại S, đi tới P để nhận kiện hàng. Sau đó chuyển mục tiêu sang G để giao hàng.')
pnl(16.0,8.6,15.6,4.0,'Ràng buộc','Bốn lệnh UP, RIGHT, DOWN, LEFT. Tường và biên bản đồ có thể khiến robot đứng yên.')
pnl(16.0,13.2,15.6,4.1,'Mục tiêu','Hoàn thành trong 100 bước, đồng thời tối đa hóa tổng reward kỳ vọng.')
# 3
start('Robot có thể trượt sang hướng vuông góc','Ví dụ lệnh UP khi p = 0,2; hướng thực tế không được biết trước')
heading(1.5,3.7,14.05,'Mô hình chuyển động')
Q(6.5,8.4,3.2,3.2,TEAL);T(6.5,9.45,3.2,1.0,'Robot',20,WHITE,True,'center')
Q(6.5,4.85,3.2,2.45,PALE);T(6.5,4.98,3.2,2.28,'UP\n80%',20,INK,True,'center')
Q(1.8,8.4,3.5,3.2,'#E6EEF3');T(1.8,9.08,3.5,1.8,'LEFT\n10%',19,INK,True,'center')
Q(10.9,8.4,3.5,3.2,'#E6EEF3');T(10.9,9.08,3.5,1.8,'RIGHT\n10%',19,INK,True,'center')
L(8.1,8.4,8.1,7.3,TEAL,.14);L(6.5,10,5.3,10,SLATE,.11);L(9.7,10,10.9,10,SLATE,.11)
T(1.8,13.1,12.6,2.9,'Khi đụng tường hoặc ra ngoài lưới, robot đứng yên và bị phạt va chạm.',19,MUTED)
heading(17,3.7,15.1,'Hàm thưởng mặc định')
table(17,5.05,[10.4,4.7],['Sự kiện','Reward'],[['Mỗi bước','−0,10'],['Va chạm (cộng thêm)','−0,50'],['Nhận hàng lần đầu','+2,00'],['Giao hàng','+10,00'],['Tiến gần đích 1 ô','+0,15'],['Đi xa đích 1 ô','−0,15']],1.25,17)
T(17,14.55,15.1,2.4,'Reward khoảng cách Manhattan chỉ áp dụng khi không đổi giai đoạn lấy hàng.',17,MUTED)
# 4
start('Baseline BFS tìm lại đường sau mỗi bước','Tìm đường ngắn nhất trong mô hình xác định, bỏ qua xác suất trượt')
traj=run_episode(BFS,'warehouse_a',0,0)['trajectory'];path=[tuple(t['position']) for t in traj]
map_grid(MAPS['warehouse_a'],2.1,4,1.47,path=path);T(2.1,16.05,12,1.0,'Đường BFS khi p = 0: 13 bước',17,TEAL,True)
heading(16,3.75,15.7,'Luồng xử lý trong act(obs)')
for i,(a,b) in enumerate([('1. Xác định đích','P nếu chưa mang hàng, ngược lại G'),('2. BFS từ vị trí hiện tại','Dùng hàng đợi FIFO, bỏ tường và ô đã thăm'),('3. Trả một hành động','Lưu hướng đầu tiên, lập kế hoạch lại ở bước sau')]):
    y=5.15+i*3.35;Q(16,y,.13,2.65,TEAL);T(16.45,y,15.1,.95,a,20,INK,True);T(16.45,y+1.0,15.0,1.8,b,17,MUTED)
T(16,15.5,15.7,1.5,'Mỗi bước: O(V + E) thời gian, O(V) bộ nhớ.',18,INK,True)
# 5
start('Value Iteration mô hình hóa sự bất định','Mỗi trạng thái gồm vị trí, trạng thái mang hàng và số bước còn lại')
pnl(1.5,3.8,14.6,4.6,'Trạng thái s = (r, c, carrying)','carrying = False: mục tiêu P.\ncarrying = True: mục tiêu G.\nSố bước còn lại h quyết định lớp chính sách.')
pnl(17.0,3.8,15.1,4.6,'Chuyển trạng thái và reward','Mỗi lệnh có 3 hướng vật lý: 1 − p, p/2, p/2. Tường, nhận hàng và giao hàng quyết định trạng thái kế tiếp.')
Q(1.5,9.3,30.65,4.2,DARK)
T(2.05,9.82,29.5,.85,'Phương trình Bellman hữu hạn',19,'#9CD8D5',True)
T(2.05,11.0,29.5,1.65,'V(h,s) = maxₐ Σ P(s′ | s,a) [R(s,a,s′) + V(h−1,s′)]',24,WHITE,True,'center')
T(1.5,14.25,30.65,2.6,'V₀(s) = 0. Giá trị tương lai sau khi giao hàng bằng 0. Lặp h từ 1 tới 100 để lưu hành động có tổng thưởng kỳ vọng lớn nhất.',20,MUTED)
# 6
start('Chính sách tối ưu được tính trước trong reset','act chỉ tra bảng theo trạng thái quan sát, không dự đoán seed')
for i,(tag,head,body) in enumerate([('MODEL','Mô hình chuyển','Tính trước trạng thái kế tiếp và reward cho mỗi hướng vật lý.'),('RESET','Tối ưu theo thời hạn','Lùi từ V₀, lưu hành động tốt nhất cho từng h và trạng thái.'),('ACT','Tra chính sách','Dùng vị trí, carrying và steps_remaining để chọn 1 trong 4 lệnh.')]):
    x=1.5+i*10.6;Q(x,4.3,9.6,.18,TEAL);T(x,4.7,9.6,.8,tag,15,TEAL,True);T(x,5.55,9.6,1.25,head,21,INK,True);T(x,7.05,9.6,3.5,body,18,MUTED)
L(1.5,11.1,32.15,11.1,GRID,.035)
value(1.5,12.0,10.1,'O(HS)','Bộ nhớ chính sách')
value(12.1,12.0,10.1,'O(4HS)','Tính toán mỗi cấu hình')
value(22.7,12.0,9.35,'O(1)','Tra hành động trung bình')
T(1.5,16.2,30.4,1.0,'H: giới hạn bước, S: số trạng thái khả thi. Cache tối đa 12 cấu hình. Không cần dữ liệu huấn luyện.',15,MUTED)
# 7
start('Thiết kế thí nghiệm: cùng map, seed và luật môi trường','3 kho × 10 seed × 6 mức trượt cho mỗi thuật toán')
for i,(name,g) in enumerate(MAPS.items()):
    x=2.2+i*10.6;T(x,3.5,8.8,.85,name.replace('_',' ').title(),19,INK,True,'center')
    map_grid(g,x+1.1,4.65,1.03)
T(2.2,13.25,29.4,1.15,'Mức trượt:   0%     20%     40%     60%     70%     80%',21,TEAL,True,'center')
Q(2.2,14.8,29.4,2.3,PALE)
T(2.65,15.15,13.7,1.4,'180 lượt / thuật toán',23,INK,True,'center')
T(17.4,15.15,13.7,1.4,'360 lượt tổng cộng',23,INK,True,'center')
T(2.2,17.25,29.4,.61,'Seed 0–9, tối đa 100 bước. Báo cáo đủ 4 chỉ số theo đề bài.',13,MUTED,False,'center')
# 8
start('Ở 20% trượt, cả hai agent đều giao đủ 30 lượt','30 lượt/thuật toán, 3 bản đồ, 10 seed mỗi bản đồ',source='Nguồn: results/comparison/summary.csv, p = 0,2')
table(1.6,4.3,[7.2,6.5,5.5,5.5,6.0],['Thuật toán','Tỷ lệ thành công','Reward TB','Bước TB','Bước TB khi đạt'],[['BFS','30/30 (100%)','11,163','18,37','18,37'],['Value Iteration','30/30 (100%)','11,317','18,33','18,33']],2.0,18)
value(2.0,11.65,14.5,'+0,154','Reward trung bình của VI so với BFS')
value(18.0,11.65,13.2,'−0,04','Bước trung bình của VI so với BFS')
T(2.0,15.95,29.5,1.15,'Chênh lệch rất nhỏ với mẫu hiện tại; chưa đủ cơ sở kết luận VI vượt trội ở p = 0,2.',19,MUTED)
# 9
start('VI giữ tỷ lệ thành công cao hơn khi trượt mạnh','Tỷ lệ thành công trên 30 episode tại từng mức trượt',source='Nguồn: results/comparison/summary.csv (6 mức, n = 30 cho mỗi thuật toán)')
chart(1.55,3.45,22.1,13.5,'success_rate','Tỷ lệ thành công (%)',0,100,[0,25,50,75,100],100)
value(24.3,4.3,7.9,'+30 pp','Ở 70%: VI 93,33%\nBFS 63,33%')
L(24.3,9.8,32.1,9.8)
value(24.3,11.0,7.9,'+70 pp','Ở 80%: VI 86,67%\nBFS 16,67%')
# 10
start('Ở mức trượt cao, VI có reward cao hơn và ít bước hơn','Reward và số bước tính trên tất cả episode, kể cả lượt hết giờ',source='Nguồn: results/comparison/summary.csv (n = 30 cho mỗi điểm)')
chart(1.5,3.45,15.0,11.5,'mean_reward','Reward trung bình',-40,20,[-40,-20,0,20])
chart(17.15,3.45,15.0,11.5,'mean_steps','Số bước trung bình',0,100,[0,25,50,75,100])
Q(1.5,15.25,30.65,1.95,PALE)
T(1.9,15.5,29.9,1.5,'Ở 70%: VI tăng 11,860 điểm reward và giảm 15,17 bước. Ở 80%, reward của VI vẫn âm.',17,INK,True)
# 11
start('Bốn chỉ số trên đủ sáu mức trượt','Tỷ lệ thành công (%) và ba giá trị trung bình; mỗi cột thuật toán dùng cùng 30 episode',source='Nguồn: results/comparison/summary.csv. Bước khi đạt chỉ tính các episode giao thành công.')
widths=[2.3]+[3.54]*8
headers=['Slip','SR BFS','SR VI','R BFS','R VI','Steps BFS','Steps VI','OK BFS','OK VI']
rows=[]
for p in DATA['slips']:
    b,v=r(p,'BFS'),r(p,'Value Iteration')
    rows.append([f'{p:.0%}',fmt(b['success_rate']*100),fmt(v['success_rate']*100),
                 fmt(b['mean_reward'],3),fmt(v['mean_reward'],3),fmt(b['mean_steps']),fmt(v['mean_steps']),
                 fmt(b['mean_steps_successful']),fmt(v['mean_steps_successful'])])
table(1.5,4.3,widths,headers,rows,1.38,16)
T(1.5,14.55,30.65,2.5,'SR: success rate. R: mean reward. Steps: mean steps toàn bộ. OK: mean steps successful. Ở p = 0,7 và 0,8, số lượt thành công khác nhau nên không so riêng cột OK để kết luận tốc độ.',17,MUTED)
# 12
start('Cùng seed, BFS có thể mắc kẹt do va chạm lặp lại','Warehouse A, seed 0, p = 0,7; cùng luật và cấu hình',source='Nguồn: results/verification/failure_cases.txt và replay từ core.runner')
for i,(alg,cls) in enumerate([('BFS',BFS),('Value Iteration',VI)]):
    x=2.1+i*16.1
    rr=run_episode(cls,'warehouse_a',0,.7,capture=True)
    visits=Counter(tuple(t['position']) for t in rr['trajectory'])
    T(x,3.45,13.6,.9,alg,21,INK,True,'center')
    map_grid(MAPS['warehouse_a'],x+2.6,4.6,1.06,visits=visits)
    metrics=('100 bước · 69 va chạm\n−43,75 reward · chưa nhận hàng' if i==0 else
             '47 bước · 14 va chạm\n+2,10 reward · giao thành công')
    T(x,13.4,13.6,2.1,metrics,19,SLATE if i==0 else TEAL,True,'center')
T(2.0,16.15,30.3,1.1,'Ô trống màu xanh đậm hơn thể hiện số lần ghé thăm nhiều hơn; S, P, G giữ màu ký hiệu.',16,MUTED,False,'center')
# 13
start('Value Iteration vẫn có thể hết giờ','Warehouse C, seed 8, p = 0,7: đã nhận hàng ở bước 4, chưa giao được',source='Nguồn: results/verification/failure_cases.txt; replay từ runner')
rr=run_episode(VI,'warehouse_c',8,.7,capture=True);last=tuple(rr['trajectory'][-1]['position'])
map_grid(MAPS['warehouse_c'],2.0,4,1.42,visits=Counter(tuple(t['position']) for t in rr['trajectory']),last=last)
T(2.0,15.7,11.4,1.2,'E: vị trí kết thúc (5, 7)',16,INK,True,'center')
value(15.6,4.15,16.0,'100 bước','25 va chạm, reward −19,30')
pnl(15.6,8.5,16,4.0,'Giới hạn','Tối ưu tổng reward kỳ vọng không đồng nghĩa tối đa hóa xác suất giao đúng hạn.')
pnl(15.6,13,16,4.2,'Hướng phát triển','Thử mục tiêu ưu tiên xác suất giao hàng, sau đó dùng reward để phân xử. Đánh giá thêm trên map và seed mới.')
# 14
start('Kiểm chứng kỹ thuật và phân công kiểm thử chéo','Kiểm thử tự động đã đạt; các bài kiểm thử chéo chia theo phần việc của nhóm',source='Nguồn: results/verification/tests.txt và crosscheck_automated.txt')
value(1.6,3.65,12,'23/23','Unittest đạt')
value(17.0,3.65,12,'10/10','Bài kiểm thử chéo tự động đạt')
table(1.6,9.1,[5.8,9.2,11.1,4.55],['Người kiểm','Phần được kiểm','Nội dung','Test'],[
['Hải','Value Iteration','Bellman, reward, map mới','3'],
['Nam','Script so sánh','CSV, cặp seed, null, CLI','3'],
['Kiên','BFS','Lập lại đường, đường ngắn, replay','4']],1.55,16)
T(1.6,15.55,30.65,1.8,'Minh chứng kiểm thử chéo cá nhân được ghi riêng trong contributions.md và results/crosschecks/. Kết quả tự động không thay thế xác nhận của người thực hiện.',17,MUTED,True)
# 15
start('Kết luận: chọn Value Iteration làm agent nộp','BFS là đối chứng hiệu quả; Value Iteration bền vững hơn trong bộ thử khi xác suất trượt cao',source='Nguồn: kết quả đánh giá nhóm 21, 360 episode.')
pnl(1.7,4.0,14.6,4.6,'Cấu hình mặc định','Cả hai đạt 100% trên 30 lượt. VI có reward cao hơn 0,154 điểm, nhưng chênh lệch nhỏ.')
pnl(17.1,4.0,15.0,4.6,'Môi trường bất định','Ở 70%: VI đạt 93,33%, BFS 63,33%. Ở 80%: VI đạt 86,67%, BFS 16,67%.')
pnl(1.7,10.1,14.6,4.7,'Khả năng triển khai','Agent độc lập, dùng thư viện chuẩn, không phụ thuộc seed. Engine không thay đổi.')
pnl(17.1,10.1,15.0,4.7,'Phạm vi kết luận','Chỉ 3 bản đồ, 10 seed mỗi mức. Cần đánh giá thêm bản đồ ẩn và mục tiêu xác suất giao hàng.')
T(1.7,16.25,30.4,1.1,'Nhóm 21: Nguyễn Đức Hải, Lê Mậu Nam, Hoàng Trung Kiên',18,INK,True,'center')

NS='''xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"'''
header='<?xml version="1.0" encoding="UTF-8"?>'
font=f'<office:font-face-decls><style:font-face style:name="MainFont" svg:font-family="{FONT}"/></office:font-face-decls>'
content=header+f'<office:document-content {NS} office:version="1.2">'+font+'<office:automatic-styles>'+''.join(P+G)+'</office:automatic-styles><office:body><office:presentation>'+''.join(f'<draw:page draw:name="Slide {i+1}" draw:master-page-name="Default">{ "".join(page) }</draw:page>' for i,page in enumerate(pages))+'</office:presentation></office:body></office:document-content>'
styles=header+f'<office:document-styles {NS} office:version="1.2">'+font+f'<office:styles/><office:automatic-styles><style:page-layout style:name="PM1"><style:page-layout-properties fo:page-width="{cm(W)}" fo:page-height="{cm(H)}" fo:margin-top="0cm" fo:margin-bottom="0cm" fo:margin-left="0cm" fo:margin-right="0cm" style:print-orientation="landscape"/></style:page-layout></office:automatic-styles><office:master-styles><style:master-page style:name="Default" style:page-layout-name="PM1"/></office:master-styles></office:document-styles>'
manifest=header+'<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.presentation" manifest:version="1.2"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/></manifest:manifest>'
out=ROOT/'docs'/'slide_report.odp'
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    z.writestr('mimetype','application/vnd.oasis.opendocument.presentation',compress_type=ZIP_STORED)
    z.writestr('content.xml',content);z.writestr('styles.xml',styles);z.writestr('META-INF/manifest.xml',manifest)
print(out, len(pages),'slides')
