"""Generate the public2.1 review XML from the retained V2.3 menu. No deployment."""
import argparse
import json
from pathlib import Path
import shutil
from xml.etree import ElementTree as ET

METRICS = ['RPM','Boost (PSI)','Horsepower','Torque (lb-ft)','Gear',
           'Oil temperature (F)','Coolant temperature (F)','System voltage (V)',
           'Road speed (MPH)','Atmospheric pressure (kPa)']
COLORS = ['Cyan','White','Blue','Green','Amber','Violet','Red','Orange','Yellow',
          'Pink','Magenta','Teal','Ice Blue']
WARNINGS = ['Warning band 1','Warning band 2','Warning band 3']

def generate(output):
    source=Path(__file__).resolve().parents[1]/'settings/SupraV23Settings'
    output.mkdir(parents=True,exist_ok=False)
    root=ET.parse(source/'SupraV22Settings.xml').getroot();app=root.find('pluginApp')
    actions,models,states=(app.find(x) for x in ('actions','models','hmiStates'))
    main=states.find("hmiState[@id='10']/components")
    texts={1:'Performance HUD',2:'Flash shift light',3:'Performance dashboard',4:'Shift light RPM',
           5:'Turn to set RPM. Saves automatically.',6:'Press to finish. Back returns.',7:'Enable shift light',
           8:'Dashboard style',9:'Tach color',10:'Wave',11:'Converge',12:'Orbit',19:'Data fields',21:'Ramp'}
    texts.update({13+i:n for i,n in enumerate(COLORS[:6])})
    def text_model(id,textid,text):
        ET.SubElement(ET.SubElement(models,'textIdModel',id=str(id),textId=str(textid)),'synonyms');texts[textid]=text
    ET.SubElement(actions,'raAction',id='113')
    ET.SubElement(models,'raBoolModel',id='163')
    text_model(263,21,'Ramp')
    ET.SubElement(states.find("hmiState[@id='12']/components"),'checkbox',action='113',id='363',model='163',text='Ramp',textModel='263')
    text_model(214,19,'Data fields')
    ET.SubElement(actions,'hmiAction',id='102',target='14')
    ET.SubElement(main,'button',id='82',action='102',model='214',text='Data fields')
    overview=ET.SubElement(ET.SubElement(states,'hmiState',id='14',text='Data fields',textModel='214'),'components')
    for slot in range(5):
        ET.SubElement(actions,'hmiAction',id=str(200+slot),target=str(20+slot))
        ET.SubElement(models,'raDataModel',id=str(900+slot),modelType='Richtext')
        ET.SubElement(overview,'button',id=str(800+slot),action=str(200+slot),model=str(900+slot),text=f'Field {slot+1}')
        choices=ET.SubElement(ET.SubElement(states,'hmiState',id=str(20+slot),text=f'Field {slot+1}',textModel=str(900+slot)),'components')
        for metric,name in enumerate(METRICS):
            index=slot*10+metric
            ET.SubElement(actions,'raAction',id=str(2000+index))
            ET.SubElement(models,'raBoolModel',id=str(1000+index))
            text_model(1100+index,4000+metric,name)
            ET.SubElement(choices,'checkbox',action=str(2000+index),id=str(3000+index),model=str(1000+index),text=name,textModel=str(1100+index))
    colors=states.find("hmiState[@id='13']/components")
    for i in range(6,len(COLORS)):
        ET.SubElement(actions,'raAction',id=str(120+i));ET.SubElement(models,'raBoolModel',id=str(170+i))
        text_model(270+i,5000+i,COLORS[i])
        ET.SubElement(colors,'checkbox',action=str(120+i),id=str(370+i),model=str(170+i),text=COLORS[i],textModel=str(270+i))
    text_model(215,20,'Tach warning colors')
    ET.SubElement(actions,'hmiAction',id='103',target='15')
    ET.SubElement(main,'button',id='83',action='103',model='215',text='Tach warning colors')
    warnings=ET.SubElement(ET.SubElement(states,'hmiState',id='15',text='Tach warning colors',textModel='215'),'components')
    for band,name in enumerate(WARNINGS):
        ET.SubElement(actions,'hmiAction',id=str(220+band),target=str(30+band))
        ET.SubElement(models,'raDataModel',id=str(950+band),modelType='Richtext')
        ET.SubElement(warnings,'button',id=str(850+band),action=str(220+band),model=str(950+band),text=name)
        choices=ET.SubElement(ET.SubElement(states,'hmiState',id=str(30+band),text=name,textModel=str(950+band)),'components')
        for color,label in enumerate(COLORS):
            index=13*band+color
            ET.SubElement(actions,'raAction',id=str(6000+index))
            ET.SubElement(models,'raBoolModel',id=str(1200+index))
            text_model(1300+index,6000+color,label)
            ET.SubElement(choices,'checkbox',action=str(6000+index),id=str(7000+index),model=str(1200+index),text=label,textModel=str(1300+index))
    ET.indent(root);ET.ElementTree(root).write(output/'SupraV22Settings.xml',encoding='UTF-8',xml_declaration=True)
    shutil.copyfile(source/'SupraV22Settings.manifest',output/'SupraV22Settings.manifest')
    (output/'texts.json').write_text(json.dumps(texts,indent=2)+'\n')
    return root

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args();generate(a.output)
