// Native menu controls for the optional minimal views. Writes remain guarded
// by the owning PluginApp and native page focus, using atomic preferences.
supra::MinimalPreferences minimalPrefs;bool minimalFocused[7]={false,false,false,false,false,false,false};
const char* minimalLabels[]={"Brightness","Shift cue color","Speed digit color","Speed alert color","Speed alert threshold","Speed alert cadence","Speed alert pulses"};
void readMinimal(){supra::readMinimalPreferences(supra::minimalPreferencePath(),minimalPrefs);}
unsigned minimalValue(unsigned k){switch(k){case 0:return minimalPrefs.brightness;case 1:return minimalPrefs.cueColor;case 2:return minimalPrefs.speedColor;case 3:return minimalPrefs.alertColor;case 4:return minimalPrefs.limitMph;case 5:return minimalPrefs.halfMs;default:return minimalPrefs.pulses;}}
void minimalModels(bmw::PluginApp* p){
 readMinimal();
 for(unsigned k=0;k<7;++k){char text[96];unsigned v=minimalValue(k);
  if(k==0)snprintf(text,sizeof(text),"Brightness: %u%%",v);
  else if(k<4)snprintf(text,sizeof(text),"%s: %s",minimalLabels[k],supra::displayColorName(v));
  else if(k==4)snprintf(text,sizeof(text),"Speed alert: %u MPH",v);
  else if(k==5)snprintf(text,sizeof(text),"Speed alert cadence: %s",v==500?"1 Hz":"0.5 Hz");
  else snprintf(text,sizeof(text),"Speed alert pulses: %u",v);
  p->updateModel(10000+k,bmw::BasicString<char>(text));
  unsigned n=k>0&&k<4?13:k==5?2:k==6?3:0;
  for(unsigned i=0;i<n;++i)p->updateModel(11000+13*k+i,v==(k==5?(i+1)*500:k==6?i+1:i));
 }
}
template<unsigned Kind>bool minimalFocus(void* p,const bmw::Parcel& a){
 if(!active||p!=current)return false;bool v=false;a.readBool(v);minimalFocused[Kind]=v;
 if(v){for(unsigned i=0;i<7;++i)if(i!=Kind)minimalFocused[i]=false;minimalModels((bmw::PluginApp*)p);
  if(Kind==0||Kind==4)((bmw::PluginApp*)p)->updateModel(12000+Kind,(int)(Kind==0?(minimalPrefs.brightness-25)/5:minimalPrefs.limitMph-20));}
 return true;
}
bool saveMinimal(void* p,unsigned kind,unsigned value){
 readMinimal();supra::MinimalPreferences next=minimalPrefs;
 switch(kind){case 0:next.brightness=value;break;case 1:next.cueColor=value;break;case 2:next.speedColor=value;break;case 3:next.alertColor=value;break;case 4:next.limitMph=value;break;case 5:next.halfMs=value;break;case 6:next.pulses=value;break;default:return false;}
 bool ok=supra::writeMinimalPreferences(supra::minimalPreferencePath(),next);minimalModels((bmw::PluginApp*)p);
 if(!ok)((bmw::PluginApp*)p)->updateModel(10000+kind,bmw::BasicString<char>("Not saved. Select again to retry."));return ok;
}
template<unsigned Kind,unsigned Value>bool selectMinimal(void* p,const bmw::Parcel&){
 if(!active||p!=current||!minimalFocused[Kind])return false;return saveMinimal(p,Kind,Kind==5?(Value+1)*500:Kind==6?Value+1:Value);
}
template<unsigned Kind>bool minimalSlider(void* p,const bmw::Parcel& a){
 if(!active||p!=current||!minimalFocused[Kind])return false;int position=-1;a.readInt32(position);
 if(position<0||position>(Kind==0?15:130))return false;return saveMinimal(p,Kind,Kind==0?25+5*position:20+position);
}
template<unsigned Kind>void initMinimalPage(bmw::PluginApp* p){
 minimalFocused[Kind]=false;bmw::ActionDelegate focusAction={p,minimalFocus<Kind>};p->addHandler(41+Kind,1,focusAction);
 if(Kind==0||Kind==4){bmw::ActionDelegate slider={p,minimalSlider<Kind>};p->addHandler(9000+100*Kind+98,slider);p->addHandler(9000+100*Kind+99,slider);return;}
 bmw::ActionDelegate choices[]={{p,selectMinimal<Kind,0>},{p,selectMinimal<Kind,1>},{p,selectMinimal<Kind,2>},{p,selectMinimal<Kind,3>},{p,selectMinimal<Kind,4>},{p,selectMinimal<Kind,5>},{p,selectMinimal<Kind,6>},{p,selectMinimal<Kind,7>},{p,selectMinimal<Kind,8>},{p,selectMinimal<Kind,9>},{p,selectMinimal<Kind,10>},{p,selectMinimal<Kind,11>},{p,selectMinimal<Kind,12>}};
 for(unsigned i=0;i<(Kind==5?2:Kind==6?3:13);++i)p->addHandler(9000+100*Kind+i,choices[i]);
}
bool shiftControlsFocus(void* p,const bmw::Parcel& a){
 if(!active||p!=current)return false;bool v=false;a.readBool(v);shiftFocused=v;
 if(v){bool saved=false;if(supra::readShiftPreference(preferencePath(),saved))flash=saved;
  ((bmw::PluginApp*)p)->updateModel(34,flash);enabledModel((bmw::PluginApp*)p);rpmModel((bmw::PluginApp*)p);}
 return true;
}
void initMinimal(bmw::PluginApp* p){
 minimalPrefs=supra::MinimalPreferences();shiftFocused=false;
 bmw::ActionDelegate f={p,fieldsFocus},sf={p,shiftControlsFocus};p->addHandler(40,1,f);p->addHandler(50,1,sf);
 for(unsigned i=51;i<58;++i)p->addHandler(i,1,f);
 initMinimalPage<0>(p);initMinimalPage<1>(p);initMinimalPage<2>(p);initMinimalPage<3>(p);initMinimalPage<4>(p);initMinimalPage<5>(p);initMinimalPage<6>(p);
}
