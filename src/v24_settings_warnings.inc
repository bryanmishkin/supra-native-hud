// Independent choices for the three fixed high-RPM tach bands. The shift
// light retains its own enable, threshold and flash controls.
bool warningFocused[3]={false,false,false};
const char* warningNames[]={"Warning band 1","Warning band 2","Warning band 3"};
void warningModels(bmw::PluginApp* p){
 for(unsigned i=0;i<3;++i){char text[80];snprintf(text,sizeof(text),"%s: %s",warningNames[i],supra::displayColorName(displayProfile.warningColors[i]));p->updateModel(950+i,bmw::BasicString<char>(text));
  for(unsigned j=0;j<supra::DisplayColors;++j)p->updateModel(1200+13*i+j,displayProfile.warningColors[i]==j);
 }
}
template<unsigned Band>bool warningFocus(void* p,const bmw::Parcel& a){
 if(!active||p!=current)return false;bool v=false;a.readBool(v);warningFocused[Band]=v;
 if(v){for(unsigned i=0;i<3;++i)if(i!=Band)warningFocused[i]=false;choiceModels((bmw::PluginApp*)p);}return true;
}
template<unsigned Band,unsigned Color>bool selectWarning(void* p,const bmw::Parcel&){
 if(!active||p!=current||!warningFocused[Band])return false;
 readProfile();supra::DisplayProfile next=displayProfile;next.warningColors[Band]=Color;
 bool ok=supra::writeDisplayProfile(profilePath(),next);choiceModels((bmw::PluginApp*)p);
 if(!ok)((bmw::PluginApp*)p)->updateModel(950+Band,bmw::BasicString<char>("Not saved. Select again to retry."));return ok;
}
template<unsigned Band>void initWarning(bmw::PluginApp* app){
 warningFocused[Band]=false;bmw::ActionDelegate f={app,warningFocus<Band>};app->addHandler(30+Band,1,f);
 bmw::ActionDelegate actions[]={{app,selectWarning<Band,0>},{app,selectWarning<Band,1>},{app,selectWarning<Band,2>},{app,selectWarning<Band,3>},{app,selectWarning<Band,4>},{app,selectWarning<Band,5>},{app,selectWarning<Band,6>},{app,selectWarning<Band,7>},{app,selectWarning<Band,8>},{app,selectWarning<Band,9>},{app,selectWarning<Band,10>},{app,selectWarning<Band,11>},{app,selectWarning<Band,12>}};
 for(unsigned i=0;i<supra::DisplayColors;++i)app->addHandler(6000+Band*13+i,actions[i]);
}
void initWarnings(bmw::PluginApp* app){
 bmw::ActionDelegate overview={app,fieldsFocus};app->addHandler(15,1,overview);
 initWarning<0>(app);initWarning<1>(app);initWarning<2>(app);
}
