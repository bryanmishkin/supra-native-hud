// One overview plus one short choice page per position; original controls stay.
bool fieldFocused[5]={false,false,false,false,false};
const char* fieldPosition(unsigned i){
 static const char* names[3][5]={{"Left","Left middle","Middle","Right middle","Right"},
 {"Upper left","Upper right","Lower left","Lower right","Center"},
 {"Middle","Upper right","Lower middle","Lower right","Inside tach"}};
 return names[style>=1&&style<=3?style-1:0][i];
}
void fieldModels(bmw::PluginApp* p){
 for(unsigned i=0;i<5;++i){char text[100];snprintf(text,sizeof(text),"%s: %s",fieldPosition(i),supra::metricDefinition(displayProfile.slots[i]).name);p->updateModel(900+i,bmw::BasicString<char>(text));
  for(unsigned j=0;j<supra::MetricCount;++j)p->updateModel(1000+10*i+j,displayProfile.slots[i]==j);
 }
}
bool fieldsFocus(void* p,const bmw::Parcel& a){if(!active||p!=current)return false;bool v=false;a.readBool(v);if(v)choiceModels((bmw::PluginApp*)p);return true;}
template<unsigned Slot>bool fieldFocus(void* p,const bmw::Parcel& a){
 if(!active||p!=current)return false;bool v=false;a.readBool(v);fieldFocused[Slot]=v;
 if(v){for(unsigned i=0;i<5;++i)if(i!=Slot)fieldFocused[i]=false;choiceModels((bmw::PluginApp*)p);}return true;
}
template<unsigned Slot,unsigned Metric>bool selectMetric(void* p,const bmw::Parcel&){
 if(!active||p!=current||!fieldFocused[Slot])return false;
 readProfile();supra::DisplayProfile next=displayProfile;next.slots[Slot]=Metric;
 bool ok=supra::writeDisplayProfile(profilePath(),next);choiceModels((bmw::PluginApp*)p);
 if(!ok)((bmw::PluginApp*)p)->updateModel(900+Slot,bmw::BasicString<char>("Not saved. Select again to retry."));return ok;
}
template<unsigned Slot>void initField(bmw::PluginApp* app){
 fieldFocused[Slot]=false;bmw::ActionDelegate f={app,fieldFocus<Slot>};app->addHandler(20+Slot,1,f);
 bmw::ActionDelegate actions[]={{app,selectMetric<Slot,0>},{app,selectMetric<Slot,1>},{app,selectMetric<Slot,2>},{app,selectMetric<Slot,3>},{app,selectMetric<Slot,4>},{app,selectMetric<Slot,5>},{app,selectMetric<Slot,6>},{app,selectMetric<Slot,7>},{app,selectMetric<Slot,8>},{app,selectMetric<Slot,9>}};
 for(unsigned i=0;i<supra::MetricCount;++i)app->addHandler(2000+Slot*10+i,actions[i]);
}
void initFields(bmw::PluginApp* app){
 bmw::ActionDelegate overview={app,fieldsFocus};app->addHandler(14,1,overview);
 initField<0>(app);initField<1>(app);initField<2>(app);initField<3>(app);initField<4>(app);
}
