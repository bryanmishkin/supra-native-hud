#!/usr/bin/env python3
"""Experimental native My Vehicle pages; no installation or runtime claim."""
import argparse,json,sys
from pathlib import Path
from xml.etree import ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from generate_minimal_menu import generate as base
from generate_v21_metric_menu import METRICS

def generate(out):
 root=base(out);app=root.find('pluginApp');actions,models,states=(app.find(x) for x in ('actions','models','hmiStates'));texts=json.loads((out/'texts.json').read_text())
 def text(i,t):
  ET.SubElement(ET.SubElement(models,'textIdModel',id=str(i),textId=str(i+20000)),'synonyms');texts[str(i+20000)]=t
 def link(parent,action,target,model,label,component):
  text(model,label);ET.SubElement(actions,'hmiAction',id=str(action),target=str(target));ET.SubElement(parent,'button',id=str(component),action=str(action),model=str(model),text=label)
 link(states.find("hmiState[@id='40']/components"),30500,58,21000,'Cluster display',31000)
 text(21001,'Cluster display');c=ET.SubElement(ET.SubElement(states,'hmiState',id='58',text='Cluster display',textModel='21001'),'components')
 for i,label in enumerate(['Mirror HUD','Independent']):
  text(21010+i,label);ET.SubElement(models,'raBoolModel',id=str(20000+i));ET.SubElement(actions,'raAction',id=str(30000+i));ET.SubElement(c,'checkbox',id=str(31010+i),action=str(30000+i),model=str(20000+i),text=label,textModel=str(21010+i))
 ET.SubElement(models,'raDataModel',id='20003',modelType='Richtext');ET.SubElement(c,'label',id='31003',model='20003',text='Factory Only unavailable while HUD is on.')
 link(c,30501,59,21002,'Cluster layout',31002)
 text(21003,'Custom fields apply to Custom layout only.');ET.SubElement(c,'label',id='31004',model='21003',text='Custom fields apply to Custom layout only.')
 text(21004,'Cluster layout');layout=ET.SubElement(ET.SubElement(states,'hmiState',id='59',text='Cluster layout',textModel='21004'),'components')
 for i,label in enumerate(['Performance','Vehicle health','Custom metrics']):
  text(21020+i,label);ET.SubElement(models,'raBoolModel',id=str(20010+i));ET.SubElement(actions,'raAction',id=str(30010+i));ET.SubElement(layout,'checkbox',id=str(31020+i),action=str(30010+i),model=str(20010+i),text=label,textModel=str(21020+i))
 for slot,position in enumerate(['Upper left','Upper right','Lower left','Lower right']):
  ET.SubElement(models,'raDataModel',id=str(20100+slot),modelType='Richtext');ET.SubElement(actions,'hmiAction',id=str(30510+slot),target=str(60+slot));ET.SubElement(c,'button',id=str(31100+slot),action=str(30510+slot),model=str(20100+slot),text=position)
  page=ET.SubElement(ET.SubElement(states,'hmiState',id=str(60+slot),text=position,textModel=str(20100+slot)),'components')
  for i,name in enumerate(METRICS):
   text(21200+slot*10+i,name);ET.SubElement(models,'raBoolModel',id=str(20200+slot*10+i));ET.SubElement(actions,'raAction',id=str(30200+slot*10+i));ET.SubElement(page,'checkbox',id=str(31200+slot*10+i),action=str(30200+slot*10+i),model=str(20200+slot*10+i),text=name,textModel=str(21200+slot*10+i))
 # Complete identifier coverage, not only the new pages.
 for group in (actions,models,states):
  ids=[x.attrib['id'] for x in group];assert len(ids)==len(set(ids))
 ids=[x.attrib['id'] for page in states for x in page.find('components')];assert len(ids)==len(set(ids))
 assert len(states.find("hmiState[@id='10']/components"))==4
 assert all(int(x.attrib['id'])<64 for x in states)
 ET.indent(root);ET.ElementTree(root).write(out/'SupraV22Settings.xml',encoding='UTF-8',xml_declaration=True);(out/'texts.json').write_text(json.dumps(texts,indent=2)+'\n');return root
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();generate(a.out)
