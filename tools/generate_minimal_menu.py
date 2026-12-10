"""Append minimal-view controls to the existing native menu; no deployment."""
import argparse,json
from pathlib import Path
from xml.etree import ElementTree as ET
from generate_v21_metric_menu import generate as base,COLORS
STYLES=['Shift cue','Shift cue + Ramp','Speed only (MPH)','Speed alert (MPH)']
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
 text_model(10020,'Minimal view settings');text_model(10021,'Turn to adjust. Saves automatically.')
 ET.SubElement(actions,'hmiAction',id='8000',target='40')
 ET.SubElement(states.find("hmiState[@id='10']/components"),'button',id='14000',action='8000',model='10020',text='Minimal view settings')
 overview=ET.SubElement(ET.SubElement(states,'hmiState',id='40',text='Minimal view settings',textModel='10020'),'components')
 for k,label in enumerate(LABELS):
  ET.SubElement(actions,'hmiAction',id=str(8001+k),target=str(41+k));ET.SubElement(models,'raDataModel',id=str(10000+k),modelType='Richtext')
  ET.SubElement(overview,'button',id=str(14001+k),action=str(8001+k),model=str(10000+k),text=label)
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
 ET.indent(root);ET.ElementTree(root).write(output/'SupraV22Settings.xml',encoding='UTF-8',xml_declaration=True)
 (output/'texts.json').write_text(json.dumps(texts,indent=2)+'\n');return root
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args();generate(a.output)
