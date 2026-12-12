// Optional native page extension. Independent preference namespace. Do not
// install this menu without its qualified matching runtime/transaction kit.
supra::ClusterDashboard clusterPrefs;
int clusterPage=-1;
const char* clusterPath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_CLUSTER_PATH");
#else
 return "/var/opt/supra-hud/v1/cluster-display";
#endif
}
void clusterModels(bmw::PluginApp* p){
 bool valid=supra::readClusterDashboard(clusterPath(),clusterPrefs);
 p->updateModel(20003,bmw::BasicString<char>(valid?"Factory Only is unavailable while HUD is on.":"Settings unreadable. No changes saved."));
 for(unsigned i=0;i<2;++i)p->updateModel(20000+i,valid&&clusterPrefs.mode==i);
 for(unsigned i=0;i<3;++i)p->updateModel(20010+i,valid&&clusterPrefs.layout==i);
 const char* positions[]={"Upper left","Upper right","Lower left","Lower right"};
 for(unsigned s=0;s<4;++s){char label[100];snprintf(label,sizeof(label),"%s: %s",positions[s],supra::metricDefinition(clusterPrefs.slots[s]).name);p->updateModel(20100+s,bmw::BasicString<char>(label));
  for(unsigned i=0;i<supra::MetricCount;++i)p->updateModel(20200+s*10+i,valid&&clusterPrefs.slots[s]==i);
 }
}
template<unsigned Page>bool clusterFocus(void* p,const bmw::Parcel& a){
 if(!active||p!=current)return false;bool v=false;a.readBool(v);
 if(v){clusterPage=Page;clusterModels((bmw::PluginApp*)p);}else if(clusterPage==int(Page))clusterPage=-1;
 return true;
}
template<unsigned Page,unsigned Value>bool clusterChoose(void* p,const bmw::Parcel&){
 if(!active||p!=current||clusterPage!=int(Page))return false;
 supra::ClusterDashboard next;if(!supra::readClusterDashboard(clusterPath(),next))return false;
 if(Page==0){if(Value>1)return false;next.mode=Value;}
 else if(Page==1){if(Value>2)return false;next.layout=Value;}
 else {if(Page>5||Value>=supra::MetricCount)return false;next.slots[Page-2]=Value;}
 bool ok=supra::writeClusterDashboard(clusterPath(),next);clusterModels((bmw::PluginApp*)p);
 if(!ok)((bmw::PluginApp*)p)->updateModel(20003,bmw::BasicString<char>("Not saved. Select again to retry."));
 return ok;
}
template<unsigned Page>void initClusterPage(bmw::PluginApp* p){
 bmw::ActionDelegate focusAction={p,clusterFocus<Page>};p->addHandler(58+Page,1,focusAction);
 bmw::ActionDelegate choices[]={{p,clusterChoose<Page,0>},{p,clusterChoose<Page,1>},{p,clusterChoose<Page,2>},{p,clusterChoose<Page,3>},{p,clusterChoose<Page,4>},{p,clusterChoose<Page,5>},{p,clusterChoose<Page,6>},{p,clusterChoose<Page,7>},{p,clusterChoose<Page,8>},{p,clusterChoose<Page,9>}};
 for(unsigned i=0;i<(Page==0?2:Page==1?3:10);++i)p->addHandler(Page<2?30000+Page*10+i:30200+(Page-2)*10+i,choices[i]);
}
void initCluster(bmw::PluginApp* p){
 clusterPage=-1;clusterPrefs=supra::ClusterDashboard();
 initClusterPage<0>(p);initClusterPage<1>(p);initClusterPage<2>(p);initClusterPage<3>(p);initClusterPage<4>(p);initClusterPage<5>(p);
}
