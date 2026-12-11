"""Generate the My Vehicle menu with explicit per-view settings; no deployment."""
import argparse,json
from pathlib import Path
from xml.etree import ElementTree as ET
from generate_v21_metric_menu import generate as base,COLORS
STYLES=['Shift cue','Shift cue + Ramp','Speed only (MPH)','Speed alert (MPH)','Horizontal bar + gear']
LABELS=['Brightness','Shift cue color','Speed digit color','Speed alert color','Speed alert threshold (MPH)','Speed alert cadence','Speed alert pulses']
def generate(output):
 root=base(output);app=root.find('pluginApp')
 # Native My Vehicle registration; preserve the complete controls/state tree.
 app.set('applicationType','VehicleInformation')
 for key in ('entryButtonFocusID','insertAfterFocusID','insertStateID'):app.attrib.pop(key,None)
 actions,models,states=(app.find(x) for x in ('actions','models','hmiStates'))
 texts=json.loads((output/'texts.json').read_text())
 def text_model(i,t):
  ET.SubElement(ET.SubElement(models,'textIdModel',id=str(i),textId=str(i+20000)),'synonyms');texts[str(i+20000)]=t
 for i,label in enumerate(STYLES):
  ET.SubElement(actions,'raAction',id=str(114+i));ET.SubElement(models,'raBoolModel',id=str(164+i));text_model(264+i,label)
  ET.SubElement(states.find("hmiState[@id='12']/components"),'checkbox',action=str(114+i),id=str(364+i),model=str(164+i),text=label,textModel=str(264+i))
 text_model(10020,'View settings');text_model(10021,'Turn to adjust. Saves automatically.')
 ET.SubElement(actions,'hmiAction',id='8000',target='40')
 ET.SubElement(states.find("hmiState[@id='10']/components"),'button',id='14000',action='8000',model='10020',text='View settings')
 overview=ET.SubElement(ET.SubElement(states,'hmiState',id='40',text='View settings',textModel='10020'),'components')
 for k,label in enumerate(LABELS):
  ET.SubElement(actions,'hmiAction',id=str(8001+k),target=str(41+k));ET.SubElement(models,'raDataModel',id=str(10000+k),modelType='Richtext')
  c=ET.SubElement(ET.SubElement(states,'hmiState',id=str(41+k),text=label,textModel=str(10000+k)),'components')
  if k in (0,4):
   for a in (98,99):ET.SubElement(actions,'raAction',id=str(9000+100*k+a))
   ET.SubElement(models,'raGaugeModel',id=str(12000+k),min='0',max=str(15 if k==0 else 130),increment='1',value=str(15 if k==0 else 50))
   ET.SubElement(c,'label',id=str(15000+100*k),model=str(10000+k),text=label)
   ET.SubElement(c,'gauge',id=str(15001+100*k),model=str(12000+k),action=str(9000+100*k+99),changeAction=str(9000+100*k+98))
   ET.SubElement(c,'label',id=str(15002+100*k),model='10021',text='Turn to adjust. Saves automatically.')
  else:
   choices=COLORS if k<4 else ['1 Hz','0.5 Hz'] if k==5 else ['1 pulse','2 pulses','3 pulses']
   for i,name in enumerate(choices):
    a=9000+100*k+i;m=11000+13*k+i;t=16000+100*k+i
    ET.SubElement(actions,'raAction',id=str(a));ET.SubElement(models,'raBoolModel',id=str(m));text_model(t,name)
    ET.SubElement(c,'checkbox',action=str(a),id=str(15000+100*k+i),model=str(m),text=name,textModel=str(t))
 # Keep proven native transitions, sliders and choice actions. Group controls
 # by their real effect rather than implying that minimal-only settings apply
 # to every dashboard. IDs/preferences/style values remain backward compatible.
 main=states.find("hmiState[@id='10']/components")
 original={int(c.attrib['id']):c for c in main}
 for c in list(main):main.remove(c)
 texts['3']='Performance HUD';texts['8']='View'
 states.find("hmiState[@id='12']").set('text','View')
 text_model(10030,'Shift light')
 ET.SubElement(actions,'hmiAction',id='8050',target='50')
 main.append(original[65]);main.append(original[80])
 ET.SubElement(main,'button',id='14050',action='8050',model='10030',text='Shift light')
 main.append(original[14000])
 shift=ET.SubElement(ET.SubElement(states,'hmiState',id='50',text='Shift light',textModel='10030'),'components')
 def note(parent,i,text):
  text_model(i,text);ET.SubElement(parent,'label',id=str(i+10000),model=str(i),text=text)
 note(shift,10031,'Not used by speed views.')
 for i in (70,64,66):shift.append(original[i])
 note(overview,10032,'Settings do not change the view.')
 note(states.find("hmiState[@id='41']/components"),10300,'All five minimal views.')
 # (title, explanatory scope, controls as action/model/label)
 tach=[(101,151,'Tach color'),(103,215,'Tach warning colors')]
 brightness=(8001,10000,'Brightness')
 cue=(8002,10001,'Shift cue color')
 speed=(8003,10002,'Speed digit color')
 groups=[
  ('Wave / Converge / Orbit','Shared by these three dashboards.',[(102,214,'Data fields')]+tach),
  ('Ramp','Fixed gear; shared tach colors.',tach),
  ('Shift cue','Cue color: all three cue views.',[brightness,cue]),
  ('Shift cue + Ramp','Cue / tach colors are shared.',[brightness,cue]+tach),
  ('Speed only (MPH)','Digit color: both speed views.',[brightness,speed]),
  ('Speed alert (MPH)','Alert controls: this view only.',[brightness,speed]+[(8001+k,10000+k,LABELS[k]) for k in (3,4,5,6)]),
  ('Horizontal bar + gear','Cue / tach colors are shared.',[brightness,cue]+tach)]
 for i,(title,scope,controls) in enumerate(groups):
  # Keep local page IDs below64: the retained native framework did not enter
  # the first draft's64/65 speed pages. Actions/components have separate IDs.
  text_model(10100+i,title);ET.SubElement(actions,'hmiAction',id=str(8060+i),target=str(51+i))
  ET.SubElement(overview,'button',id=str(14100+i),action=str(8060+i),model=str(10100+i),text=title)
  page=ET.SubElement(ET.SubElement(states,'hmiState',id=str(51+i),text=title,textModel=str(10100+i)),'components')
  note(page,10200+i,scope)
  for j,(action,model,label) in enumerate(controls):
   ET.SubElement(page,'button',id=str(17000+100*i+j),action=str(action),model=str(model),text=label)
 ET.indent(root);ET.ElementTree(root).write(output/'SupraV22Settings.xml',encoding='UTF-8',xml_declaration=True)
 (output/'texts.json').write_text(json.dumps(texts,indent=2)+'\n');return root
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args();generate(a.output)
