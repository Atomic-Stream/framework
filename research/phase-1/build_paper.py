"""Render paper.md to PDF using Pandoc's JSON AST and ReportLab."""
import subprocess,json,html,re
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,LongTable,TableStyle,Image,KeepTogether,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage
ROOT=Path(__file__).resolve().parent
fontdir=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('Body','DejaVuSerif.ttf'),('BodyBold','DejaVuSerif-Bold.ttf'),('BodyItalic','DejaVuSerif-Italic.ttf'),('BodyBoldItalic','DejaVuSerif-BoldItalic.ttf'),('UI','DejaVuSans.ttf'),('UIBold','DejaVuSans-Bold.ttf'),('UIItalic','DejaVuSans-Oblique.ttf'),('Mono','DejaVuSansMono.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBoldItalic')
pdfmetrics.registerFontFamily('UI',normal='UI',bold='UIBold',italic='UIItalic',boldItalic='UIBold')
W,H=A4; M=52; CW=W-2*M
navy='#163e50';teal='#197a79';grey='#526373';ink='#192631'
def style(n,font,size,lead,**kw):
 return ParagraphStyle(n,fontName=font,fontSize=size,leading=lead,**({'textColor':colors.HexColor(ink)}|kw))
styles={
'text':style('body','Body',10.0,14.0,spaceAfter=5.5,allowWidows=0,allowOrphans=0),
'h1':style('h1','UIBold',17,22,textColor=colors.HexColor(navy),spaceBefore=12,spaceAfter=7,keepWithNext=True),
'h2':style('h2','UIBold',12.5,17,textColor=colors.HexColor(navy),spaceBefore=11,spaceAfter=5,keepWithNext=True),
'h3':style('h3','UIBold',11,15,spaceBefore=8,spaceAfter=4,keepWithNext=True),
'list':style('list','Body',10.0,13.8,leftIndent=13,firstLineIndent=-12,spaceAfter=4,allowWidows=0,allowOrphans=0),
'ref':style('ref','Body',9.2,12.2,leftIndent=13,firstLineIndent=-12,spaceAfter=3),
'cell':style('cell','UI',8.4,11.1),
'headcell':style('headcell','UIBold',8.4,11.1,textColor=colors.white),
'caption':style('caption','UI',8.6,12,textColor=colors.HexColor(grey),spaceAfter=10),
'cover':style('cover','UIBold',28,33,textColor=colors.HexColor(navy),spaceAfter=12),
'subtitle':style('subtitle','UI',15,21,textColor=colors.HexColor(grey),spaceAfter=10),
'meta':style('meta','UI',10,15,textColor=colors.HexColor(grey),spaceAfter=9),
'loop':style('loop','UIBold',10.3,17,textColor=colors.HexColor(navy),alignment=1),
}
# remove duplicate textColor by allowing explicit style override
doc=json.loads(subprocess.check_output(['pandoc',str(ROOT/'paper.md'),'-t','json']))
def inline(a):
 out=''
 for d in a:
  t=d['t'];c=d.get('c')
  if t=='Str':out+=html.escape(c)
  elif t in ('Space','SoftBreak'):out+=' '
  elif t=='LineBreak':out+='<br/>'
  elif t in ('Strong','Emph','Strikeout','Superscript','Subscript'):
   tag={'Strong':'b','Emph':'i','Strikeout':'strike','Superscript':'super','Subscript':'sub'}[t];out+=f'<{tag}>'+inline(c)+f'</{tag}>'
  elif t=='Code':out+='<font name="Mono" size="8">'+html.escape(c[1])+'</font>'
  elif t=='Link':
   label=inline(c[1]);url=html.escape(c[2][0],quote=True);out+=f'<a href="{url}" color="{teal}">{label}</a>'
  elif t=='Quoted':out+='“'+inline(c[1])+'”'
  elif t=='Span':out+=inline(c[1])
  elif t=='Math':out+=html.escape(c[1])
  else:raise ValueError(t)
 return out
def para(s,k='text'):return Paragraph(s,styles[k])
def table(b):
 attr,cap,cols,head,bodies,foot=b
 rows=head[1]+[r for x in bodies for r in x[2]+x[3]]+foot[1]
 data=[]
 for i,r in enumerate(rows):
  data.append([para(' '.join(inline(c['c']) for c in cell[4]),'headcell' if i<len(head[1]) else 'cell') for cell in r[1]])
 # Width weights from text lengths, maintaining room for labels and numeric values.
 lens=[max(len(data[r][i].getPlainText()) for r in range(len(data))) for i in range(len(data[0]))]
 weights=[min(36,max(8,l**.72*2.15)) for l in lens]
 if len(weights)==2 and max(lens)>100:weights=[.34,.66] if lens[1]>=lens[0] else [.60,.40]
 widths=[CW*w/sum(weights) for w in weights]
 tb=LongTable(data,colWidths=widths,repeatRows=len(head[1]),hAlign='LEFT',splitByRow=True)
 tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,len(head[1])-1),colors.HexColor(navy)),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,len(head[1])),(-1,-1),[colors.white,colors.HexColor('#edf4f4')]),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#cbd9dc'))]))
 return [KeepTogether([Spacer(1,3),tb,Spacer(1,8)])]
def blocks(bb):
 out=[]; refs=False
 for b in bb:
  t=b['t'];c=b['c']
  if t in ('Para','Plain'):out.append(para(inline(c)))
  elif t=='Header':
   heading=inline(c[2]);refs=heading=='References';out.append(para(heading,'h'+str(min(c[0],3))))
  elif t=='Table':out.extend(table(c))
  elif t=='OrderedList' or t=='BulletList':
   items=c[1] if t=='OrderedList' else c
   for i,item in enumerate(items):
    for j,b2 in enumerate(item):
     marker=(str(i+c[0][0])+'.' if t=='OrderedList' else '•') if j==0 else ''
     out.append(para(marker+' '+inline(b2['c']),'ref' if refs else 'list'))
   out.append(Spacer(1,4))
  elif t=='Figure':
   img=c[2][0]['c'][0]['c'];path=ROOT/img[2][0]
   with PILImage.open(path) as im: a=im.width/im.height
   w=CW*.94;out.append(KeepTogether([Image(str(path),width=w,height=w/a),para('Figure. '+inline(c[1][1][0]['c']),'caption')]))
  elif (t=='RawBlock' and 'class="loop"' in c[1]) or (t=='Div' and 'loop' in c[0][1]):
   p=para('Intent → Discovery / PoC → Council decision<br/>↓<br/>Build / checks → Release → Feedback / learning<br/><font name="UI" size="8.5">Learning can generate new intent; domain accountability continues.</font>','loop')
   box=LongTable([[p]],colWidths=[CW]);box.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#edf4f4')),('BOX',(0,0),(-1,-1),.7,colors.HexColor('#a5c1c3')),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]));out.extend([box,Spacer(1,7)])
  else:raise ValueError(t)
 return out
flow=[Spacer(1,4),para('ATOMIC STREAM  /  RESEARCH','meta'),para('When development stops being the bottleneck','cover'),para('A simulation-based stress test of the Atomic Stream operating model','subtitle'),para('Julia Waanders','meta'),para('28 December 2026  |  Working paper v0.1  |  Review draft','meta'),Spacer(1,3)]
flow+=blocks(doc['blocks'])
def page(c,d):
 c.setTitle('When development stops being the bottleneck');c.setAuthor('Julia Waanders')
 c.setStrokeColor(colors.HexColor(teal));c.setLineWidth(2);c.line(M,H-33,W-M,H-33)
 c.setStrokeColor(colors.HexColor('#c6d4d7'));c.setLineWidth(.5);c.line(M,35,W-M,35)
 c.setFont('UI',8);c.setFillColor(colors.HexColor(grey));c.drawString(M,23,'ATOMIC STREAM  /  WORKING PAPER v0.1');c.drawRightString(W-M,23,str(d.page))
pdf=ROOT/'Atomic-Stream-Research-Working-Paper.pdf'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=M,rightMargin=M,topMargin=46,bottomMargin=48,title='When development stops being the bottleneck',author='Julia Waanders').build(flow,onFirstPage=page,onLaterPages=page)
print(pdf)
