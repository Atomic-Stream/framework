// Atomic Stream Phase 2, protocol v0.1. No external API or labour-market data.
// A quarter-hour, single-threaded deterministic event/resource simulation.
// C++17; an independent Python runner partitions configurations and verifies hashes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
static constexpr int DAY=32, WEEK=160, MAXPAIR=15, MAXPEOPLE=64;
enum Stage {UP,ASSIGN,INTENT,PREP,CUSTOMER,EVIDENCE,COUNCIL,BUILD,AGENT,CHECK,EXCEPTION,RELEASE,AUTO,OBSERVE,FEEDBACK,DONE,DISCARD,NS};
static const char* STAGE[]={"upstream","assign","intent","prep","customer","evidence","council","build","agent","check","exception","release","auto","observe","feedback","done","discard"};
enum Res {PO,DEV,CO,ORCH,PLAT,NR};
static const char* RESOURCE[]={"po","dev","council","orchestrator","platform"};
enum Use {FREE,FIXED,MAINT,PROTECTED,HAND,DOC,REPAIR,SWITCH,DISC,BUILDLAB,JOINT,REVIEW,REL,FEED,HELP,CONTEXT,NU};
static const char* USENAME[]={"free","fixed","maintenance","protected","handover","documentation","repair","switch","discovery","build","joint","review","release","feedback","assistance","context"};
enum Cat {CAT_DISC,CAT_BUILD,CAT_REVIEW,CAT_RELEASE,CAT_FEEDBACK,CAT_NONE};
static void req(bool b,const string&s){if(!b)throw runtime_error(s);}
static U mix(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
static U key(U a,U b){return mix(a ^ mix(b));}
static double uniform(U k){return ((mix(k)>>11)+.5)*(1.0/9007199254740992.0);}
static int slots(double h){return max(0,(int)llround(h*4));}
static int roundday(double d){return max(1,(int)llround(d*DAY));}
static double quant(vector<double> x,double q){if(x.empty())return numeric_limits<double>::quiet_NaN(); sort(x.begin(),x.end());double k=(x.size()-1)*q;int i=(int)k;return x[i]+(x[min(i+1,(int)x.size()-1)]-x[i])*(k-i);}
static double avg(const vector<double>& x){return x.empty()?numeric_limits<double>::quiet_NaN():accumulate(x.begin(),x.end(),0.)/x.size();}
static double divide(double x,double y){return y?x/y:numeric_limits<double>::quiet_NaN();}
static vector<string> split(const string& s){vector<string> v;istringstream a(s);string f;while(getline(a,f,',')){if(!f.empty()&&f.back()=='\r')f.pop_back();v.push_back(f);}return v;}
struct Config {
 string id="TEST";
 int pairs=5,days=60,week_hours=35,wip=4,policy=0,assist=0,roster=0,absence=0,pool=0,imbalance=0,arrangement=0,scaled=0,scale_schedule=0,perturb=0,priority=0;
 double arrivals=3,build=4,discovery=6,customer=3,agent=4,tier1=.6,revision=.25,cv=.3,maintenance=.2,council=2,orch=1,platform=3,dep=.25,sw=0,assist_eff=1,council_setup=0,hand=.75,mismatch=.15,protect=0,context=1,borrow_eff=1;
 // Test-only overrides. Not accepted in the design CSV, never used in outcome runs.
 bool toy=false; int toy_count=0,toy_domain=0,toy_tier=1; double toy_revision=-1; bool no_feedback=false,no_exception=false,no_overhead=false;
 static Config from(const vector<string>&h,const vector<string>&r){
  req(h.size()==r.size(),"malformed config row");map<string,string> m;for(size_t i=0;i<h.size();++i)m[h[i]]=r[i];
  Config c;c.id=m.at("config_id");
  #define I(name) c.name=stoi(m.at(#name))
  #define D(name) c.name=stod(m.at(#name))
  I(pairs);I(days);I(week_hours);I(wip);I(policy);I(assist);I(roster);I(absence);I(pool);I(imbalance);I(arrangement);I(scaled);I(scale_schedule);I(perturb);I(priority);
  D(arrivals);D(build);D(discovery);D(customer);D(agent);D(tier1);D(revision);D(cv);D(maintenance);D(council);D(orch);D(platform);D(dep);c.sw=stod(m.at("switch"));D(assist_eff);D(council_setup);D(hand);D(mismatch);D(protect);D(context);D(borrow_eff);
  #undef I
  #undef D
  req(c.pairs>=2&&c.pairs<=MAXPAIR&&(c.days==60||c.days==120),"bad study dimensions");
  req(c.assist>=0&&c.assist<=2&&c.policy>=0&&c.policy<=3&&c.pool>=0&&c.pool<=2,"bad policy");return c;
 }
};
struct Person {
 int domain,role,partner;vector<uint8_t> attend,use;int last=CAT_NONE,swTarget=CAT_NONE,swLeft=0;
 Person(int d,int r,int j,int horizon):domain(d),role(r),partner(j),attend(horizon),use(horizon){}
};
struct Review{int tier,start,first=-1,complete=-1; bool yes=false;};
struct Item {
 U id;int domain,arrival;bool external,low,approved=false,checked=false,presented=false;
 Stage stage=UP;int enter=0,ready=0,rem=0,eligible=0,attempt=0,review=-1,votes=0,lastBuildDomain=-1,lastPO=-1,lastDev=-1,release=-1,discard=-1,buildReady=-1,firstBuild=-1;
 int delegated=-1,handedAssist=-1,fallbackPO=-1,fallbackDev=-1,fallPO=0,fallDev=0;bool did=false,borrowWorked=false,liveBooked=false;int liveDone=-1;
 array<int,MAXPAIR> borrowRem{};array<bool,MAXPAIR> borrowHand{};bool inActive=false;
};
struct Domain{int arrived=0,follow=0,released=0,externalReleased=0,discarded=0,wip=0;deque<int> upstream;vector<int> po,dev;};
struct MetricRow {
 vector<string> names;vector<double> vals;
 void put(const string& n,double v){names.push_back(n);vals.push_back(v);}
};
struct Engine{
 Config c;U seed;int H,NW,t=0;vector<Person> people;vector<Domain> ds;vector<Item> items;vector<int> active;vector<Review> reviews;
 vector<array<array<int,2>,MAXPAIR>> syncEnd; // week/domain/role, completion slot, -1 if unavailable
 vector<array<int,4>> snaps;vector<int> weekly;
 int orchId,archId;int coBudget,orchBudget,platBudget,orchLeft=0,platLeft=0;
 array<int,DAY> window{}; // permitted window: 0 none, 1 both, 2 async only, 3 live only, 4 setup
 vector<array<int,DAY>> councilCalendar;vector<int> platformUse,orchActual;int councilReserved=0,councilSetupUsed=0,adaptiveDays=0;
 array<double,NR> block{},tail{};array<array<double,NR>,NS> stageBlock{};array<double,NS> stageWait{},externalTime{};
 double upstreamIntegral=0,wipIntegral=0,waitingIntegral=0,upstreamAgeIntegral=0;
 int fixedMiss=0,maintMiss=0,protectedMiss=0,handoffMiss=0,repairMiss=0,docMiss=0,asyncFallbacks=0,interruptions=0,extraPairSlots=0;
 int borrowedReleases=0,borrowedStarted=0,assistSlots=0,setupMiss=0;double realizedPrepSlots=0,realizedEvidenceSlots=0,realizedBuildSlots=0;int np=0,ne=0,nb=0;
 vector<double> readyBuildWait;vector<vector<double>> domainReleaseLead,domainMature;
 Engine(Config cfg,U s):c(cfg),seed(s),H(cfg.days*DAY),NW((cfg.days+4)/5),ds(cfg.pairs),syncEnd(NW),snaps(NW),weekly(NW),councilCalendar(cfg.days),platformUse(H),orchActual(cfg.days),domainReleaseLead(cfg.pairs),domainMature(cfg.pairs){
  items.reserve(c.pairs*c.days*3+100);active.reserve(c.pairs*30+100);
  for(auto&w:syncEnd)for(auto&d:w)d.fill(-1);
  init_people();init_budgets();init_calendar();
 }
 U rndkey(const Item&i,int purpose,int attempt=0)const{return key(key(key(seed,i.id),purpose),attempt);}
 double u(const Item&i,int purpose,int attempt=0)const{return uniform(rndkey(i,purpose,attempt));}
 int effort(const Item&i,double mean,int purpose,int attempt=0,int minimum=1)const{
  if(c.toy&&mean==0)return 0;
  double z=sqrt(-2*log(u(i,purpose,attempt)))*cos(6.283185307179586*u(i,purpose+1000,attempt));
  double sigma=sqrt(log(1+c.cv*c.cv)), draw=mean*exp(sigma*z-.5*sigma*sigma);
  return max(minimum,slots(draw));
 }
 int count_arrivals(int d,int day)const{
  if(c.toy)return d==c.toy_domain&&day==0?c.toy_count:0;
  double weight=1.;
  bool high=c.arrangement?(d>=c.pairs/2):(d%2==1);
  if(c.imbalance==1)weight=high?1.5:.5;
  if(c.imbalance==2)weight=high?1.75:.25;
  double l=c.arrivals*weight/5.;double p=exp(-l),acc=p,r=uniform(key(key(key(seed,601),d),day));int k=0;
  while(r>acc){++k;p*=l/k;acc+=p;if(k>1000)throw runtime_error("arrival inversion failed");}
  return k;
 }
 void addPerson(int d,int role,int j,int hours,bool split){
  int pid=(int)people.size();people.emplace_back(d,role,j,H);auto &p=people.back();
  if(d>=0){(role==PO?ds[d].po:ds[d].dev).push_back(pid);}
  U rk=key(key(key(seed,900),d+5),10*role+j);
  int vac=-1;set<int>sick;
  if(d>=0&&c.absence){U vk=c.absence==2&&split?key(key(key(seed,900),d+5),10*role):rk;vac=1+(int)(uniform(key(vk,901))*10);
   vector<pair<U,int>> choices;
   for(int day=0;day<c.days;++day){int w=day%5;bool on=!split||(j==0?w<3:w>=2);if(on&&day/5!=vac)choices.emplace_back(mix(key(key(rk,902),day)),day);}
   sort(choices.begin(),choices.end());int n=split?1+(uniform(key(rk,903))<.2):2;for(int k=0;k<n&&k<(int)choices.size();++k)sick.insert(choices[k].second);
  }
  for(int day=0;day<c.days;++day){
   int w=day%5,n=28;
   if(d>=0){
    if(split){if((j==0&&w>2)||(j==1&&w<2))n=0;else if(w==2&&hours==17)n=14;}
    else if(c.week_hours==28)n=w<2?23:22;else if(c.week_hours==40)n=32;
    if(vac==day/5||sick.count(day))n=0;
   }
   for(int j2=0;j2<n;j2++)p.attend[day*DAY+j2]=1;
  }
 }
 void init_people(){
  for(int d=0;d<c.pairs;++d){
   bool ps=c.roster!=0,dd=c.roster==3||c.roster==4;
   if(!ps)addPerson(d,PO,0,35,false);else for(int j=0;j<2;++j)addPerson(d,PO,j,(c.roster==1||c.roster==3)?17:21,true);
   if(!dd)addPerson(d,DEV,0,35,false);else for(int j=0;j<2;++j)addPerson(d,DEV,j,c.roster==3?17:21,true);
  }
  orchId=people.size();addPerson(-1,ORCH,0,35,false);archId=people.size();addPerson(-1,CO,0,35,false);
  if(c.perturb==1||c.perturb==2){
   for(int day=0;day<c.days;++day)for(int k=0;k<4;++k){int d=(day*4+k)%c.pairs;int pid=(c.perturb==1?ds[d].po:ds[d].dev)[0];int tt=day*DAY;for(int j=0;j<DAY;++j)if(!people[pid].attend[tt+j]){people[pid].attend[tt+j]=1;extraPairSlots++;break;}}
  }
 }
 void init_budgets(){
  if(c.scaled){
   double scale=min(c.pairs/5.,7./3.);
   coBudget=max(1,(int)floor(c.council*4*scale+1e-8));orchBudget=max(1,(int)floor(c.orch*4*scale+1e-8));if(coBudget+orchBudget>28)orchBudget=28-coBudget;
   platBudget=max(1,(int)floor(c.platform*4*c.pairs/5.+1e-8));
  }else{coBudget=slots(c.council);orchBudget=slots(c.orch);platBudget=slots(c.platform);}
  if(c.perturb==3)coBudget+=4;
  if(c.perturb==4)orchBudget+=4;
  if(c.perturb==5)platBudget+=4;
  req(coBudget+orchBudget<=28,"Orchestrator reservations exceed attendance");
 }
 bool available(int p,int at)const{return p>=0&&at>=0&&at<H&&people[p].attend[at]&&people[p].use[at]==FREE;}
 void charge(int p,int at,Use u){req(available(p,at),"person double-booked or absent");people[p].use[at]=u;}
 int firstFree(const vector<int>& ids,int at) const {for(int p:ids)if(available(p,at))return p;return -1;}
 vector<int> freeList(int p,int first,int last)const{vector<int> v;for(int i=first;i<min(last,H);++i)if(available(p,i))v.push_back(i);return v;}
 int spread(int p,const vector<int>& list,int n,Use use){
  n=min(n,(int)list.size());for(int j=0;j<n;++j){int idx=(int)(((j+.5)*list.size())/n);charge(p,list[idx],use);}return n;
 }
 void init_calendar(){
  if(c.no_overhead)return;
  for(int w=0;w<NW;++w)for(int d=0;d<c.pairs;++d)for(int role=0;role<2;++role){
   auto&ids=(role==PO?ds[d].po:ds[d].dev);int target=role==PO?16:12;
   // Routine coordination assigned once per accountability across weekdays.
   for(int j=0;j<5;++j){int day=w*5+j;if(day>=c.days)break;int begin=DAY*day;
    int amount=target/5+(j<target%5);int leader=ids.size()==1?ids[0]:ids[j>2?1:0];
    vector<int> f=freeList(leader,begin,begin+DAY);if(f.empty()&&ids.size()>1){leader=ids[1-(leader==ids[1])];f=freeList(leader,begin,begin+DAY);}
    // If the designated person is absent, use whichever partner is present.
    if(f.empty()&&ids.size()>1){for(int p:ids){auto fs=freeList(p,begin,begin+DAY);if(!fs.empty()){leader=p;f=move(fs);break;}}}
    fixedMiss+=amount-spread(leader,f,amount,FIXED);
   }
   if(ids.size()==2){
    int day=w*5+2,needed=slots(c.hand),done=0,last=-1;
    if(day<c.days){
     for(int i=day*DAY;i<(day+1)*DAY&&done<needed;++i)if(available(ids[0],i)&&available(ids[1],i)){charge(ids[0],i,HAND);charge(ids[1],i,HAND);++done;last=i+1;}
     if(done==needed)syncEnd[w][d][role]=last;else handoffMiss+=2*(needed-done);
    }
    for(int p:ids){
     vector<int> f=freeList(p,w*WEEK,(w+1)*WEEK);
     docMiss+=2-spread(p,f,2,DOC);
     U k=key(key(key(seed,950),d),100*role+people[p].partner+1000*w);
     if(uniform(k)<c.mismatch){f=freeList(p,w*WEEK,(w+1)*WEEK);int n=min(8,(int)f.size());for(int i=0;i<n;++i)charge(p,f[i],REPAIR);repairMiss+=8-n;}
    }
   }
  }
  // Maintenance and protection are predetermined reservations, not extra releases.
  for(int p=0;p<orchId;++p)for(int w=0;w<NW;++w){
   auto f=freeList(p,w*WEEK,(w+1)*WEEK);int n=llround(c.maintenance*f.size());maintMiss+=n-spread(p,f,n,MAINT);
   int present=0;for(int tt=w*WEEK;tt<min((w+1)*WEEK,H);++tt)present+=people[p].attend[tt];
   f=freeList(p,w*WEEK,(w+1)*WEEK);n=llround(c.protect*present);protectedMiss+=n-spread(p,f,n,PROTECTED);
  }
 }
 bool prepare(int p,int cat,int at){
  if(!available(p,at))return false;
  auto &z=people[p];int n=slots(c.sw);
  if(n==0||z.last==CAT_NONE||z.last==cat){z.swTarget=CAT_NONE;z.swLeft=0;return true;}
  if(z.swTarget!=cat||z.swLeft==0){z.swTarget=cat;z.swLeft=n;}
  charge(p,at,SWITCH);if(--z.swLeft==0){z.last=cat;z.swTarget=CAT_NONE;}return false;
 }
 void worked(int p,int cat,int at,Use use){charge(p,at,use);people[p].last=cat;people[p].swTarget=CAT_NONE;people[p].swLeft=0;}
 bool inherited(Item&i,int p,int role,int at){
  // Borrowing between domains is charged by borrow(); this is within a shared accountability.
  if(people[p].domain!=i.domain)return true;
  int &last=role==PO?i.lastPO:i.lastDev;
  if(last<0||last==p||people[last].domain!=i.domain||people[last].role!=role)return true;
  int h=syncEnd[at/WEEK][i.domain][role];if(h>=0&&h<=at)return true;
  int &to=role==PO?i.fallbackPO:i.fallbackDev,&left=role==PO?i.fallPO:i.fallDev;
  if(to!=p||left==0){to=p;left=4;asyncFallbacks++;}
  if(available(p,at)){charge(p,at,HAND);i.did=true;if(--left==0)last=p;}return false;
 }
 bool ownReady(Item&i,int p,int role,int cat,int at){return available(p,at)&&inherited(i,p,role,at)&&prepare(p,cat,at);}
 Item& item(int id){return items[id];}
 void newItem(int domain,int day,int index,int time,bool ext,U parent=0){
  Item x;x.domain=domain;x.external=ext;x.arrival=time;x.enter=time;x.ready=time;
  x.id=ext?key(key(0x455854ULL,domain),((U)day<<32)|index):key(0x46454544ULL,parent);
  x.low=c.toy?c.toy_tier==1:u(x,1)<c.tier1;x.borrowRem.fill(-1);
  int id=items.size();items.push_back(x);ds[domain].upstream.push_back(id);if(ext)ds[domain].arrived++;else ds[domain].follow++;
 }
 static bool isPre(Stage s){return s>=ASSIGN&&s<=AUTO;}
 bool isExternal(Stage s){return s==CUSTOMER||s==AGENT||s==AUTO||s==OBSERVE;}
 void setWork(Item&i,Stage s,int n,int earliest,int eligible=0){
  req(n>0,"zero service phase");i.stage=s;i.enter=earliest;i.ready=earliest;i.rem=n*2;i.eligible=eligible*2;i.delegated=-1;i.handedAssist=-1;i.liveBooked=false;i.liveDone=-1;
 }
 void setWait(Item&i,Stage s,int n,int earliest){i.stage=s;i.enter=earliest;i.ready=earliest+n;i.rem=0;i.eligible=0;i.liveBooked=false;}
 void startPrep(Item&i,int at){
  int n=effort(i,c.discovery*(2./3)*(i.attempt?.75:1),20,i.attempt);realizedPrepSlots+=n;np++;setWork(i,PREP,n,at,n/2);
 }
 void startEvidence(Item&i,int at){
  int n=effort(i,c.discovery/3,21,i.attempt);realizedEvidenceSlots+=n;ne++;setWork(i,EVIDENCE,n,at,n/2);
 }
 void requestReview(Item&i,int at){
  i.review=reviews.size();reviews.push_back({i.low?1:2,at});i.votes=0;setWork(i,COUNCIL,1,at);
 }
 void finishReview(Item&i,int at){
  req(i.stage==COUNCIL&&i.review>=0,"review state");auto&r=reviews[i.review];req(r.complete<0&&i.votes==3,"must have two votes");
  r.complete=at;bool nogo=(c.toy&&c.toy_revision>=0)?c.toy_revision==1:u(i,30,i.attempt)<c.revision;r.yes=!nogo;
  if(nogo){
   if(i.attempt==2){i.stage=DISCARD;i.discard=at;ds[i.domain].discarded++;ds[i.domain].wip--;return;}
   i.attempt++;startPrep(i,at);
  }else{
   i.approved=true;int total=effort(i,c.build,22,0,4);realizedBuildSlots+=total;nb++;int solo=total-3;i.buildReady=at;setWork(i,BUILD,solo,at,solo/4);
  }
 }
 void markRelease(Item&i,int at){
  req(i.approved&&i.checked&&i.release<0&&isPre(i.stage),"release gate invariant");
  i.release=at;ds[i.domain].released++;ds[i.domain].externalReleased+=i.external;ds[i.domain].wip--;if(i.borrowWorked)borrowedReleases++;
  weekly[min(NW-1,max(0,(at-1)/WEEK))]++;
  domainReleaseLead[i.domain].push_back((at-i.arrival)/double(DAY));
  int wait=roundday(5+5*u(i,60));setWait(i,OBSERVE,wait,at);
 }
 void afterCheck(Item&i,int at){
  i.checked=true;
  if(!c.no_exception&&u(i,50)<.1)setWork(i,EXCEPTION,2,at);
  else if(i.low)setWait(i,AUTO,1,at);else setWork(i,RELEASE,2,at);
 }
 void completeWork(Item&i,int at){
  switch(i.stage){
   case ASSIGN:setWork(i,INTENT,8,at);break;
   case INTENT:startPrep(i,at);break;
   case PREP:setWait(i,CUSTOMER,roundday(c.customer*(.5+u(i,40,i.attempt))),at);break;
   case EVIDENCE:requestReview(i,at);break;
   case BUILD:setWait(i,AGENT,slots(c.agent),at);break;
   case CHECK:afterCheck(i,at);break;
   case EXCEPTION:if(i.low)setWait(i,AUTO,1,at);else setWork(i,RELEASE,2,at);break;
   case RELEASE:markRelease(i,at);break;
   case FEEDBACK:{int domain=i.domain;U parent=i.id;bool follow=u(i,62)<.25;i.stage=DONE;if(follow)newItem(domain,at/DAY,0,at,false,parent);break;}
   default:throw runtime_error("unexpected work completion");
  }
 }
 void progress(Item&i,int units,int at){
  req(!i.did&&i.rem>0&&i.ready<=at,"phase progressed twice / too early");
  i.did=true;int take=min(units,i.rem);i.rem-=take;i.eligible=max(0,i.eligible-take);
  if(i.rem==0)completeWork(i,at+1);
 }
 void externalTransitions(int at){
  // Completion events at an exact horizon are counted. No new service after horizon.
  for(int id:active){auto&i=item(id);i.did=false;if(i.ready>at)continue;
   if(i.stage==COUNCIL&&i.liveBooked&&i.liveDone<=at){i.votes=3;finishReview(i,at);}
   else if(i.stage==CUSTOMER)startEvidence(i,at);
   else if(i.stage==AGENT)setWork(i,CHECK,3,at);
   else if(i.stage==AUTO)markRelease(i,at);
   else if(i.stage==OBSERVE){if(!c.no_feedback&&u(i,61)<.3)setWork(i,FEEDBACK,2,at,1);else i.stage=DONE;}
  }
  active.erase(remove_if(active.begin(),active.end(),[&](int j){auto s=item(j).stage;if(s==DONE||s==DISCARD){item(j).inActive=false;return true;}return false;}),active.end());
 }
 void admit(int at){
  for(int d=0;d<c.pairs;++d){auto&z=ds[d];while(!z.upstream.empty()&&(c.wip==0||z.wip<c.wip)){
    int id=z.upstream.front();if(item(id).arrival>at)break;z.upstream.pop_front();auto&i=item(id);setWork(i,ASSIGN,slots(c.dep),at);active.push_back(id);i.inActive=true;z.wip++;
  }}
 }
 bool oldest(int a,int b)const{
  const auto&x=items[a];const auto&y=items[b];
  if(x.enter!=y.enter)return x.enter<y.enter;
  if(x.arrival!=y.arrival)return x.arrival<y.arrival;
  return x.id<y.id;
 }
 bool ready(const Item&i,Stage s,int at)const{return i.stage==s&&i.ready<=at&&!i.did;}
 void dayStart(int day){
  orchLeft=orchBudget;platLeft=platBudget;window.fill(0);
  auto put=[&](int begin,int n,int kind){for(int k=begin;k<begin+n;++k){req(k>=0&&k<28&&window[k]==0,"invalid/overlapping Council windows");window[k]=kind;}if(c.council_setup>0&&n>0)window[begin]=4;};
  if(c.policy==0){put(c.scale_schedule?0:4,coBudget,1);}
  else{
   for(int k:{0,8,16,24})put(k,1,2);
   put(9,4,3);
   int count=0,age=0;for(int id:active){auto&i=item(id);if(i.stage==COUNCIL&&!i.low&&!i.liveBooked&&i.ready<=day*DAY){count++;age=max(age,day*DAY-reviews[i.review].start);}}
   if(c.policy==3||(c.policy==2&&(count>=2||age>=2*DAY))){put(18,4,3);adaptiveDays++;}
  }
  councilCalendar[day]=window;
  for(int w:window)councilReserved+=2*(w!=0);
  for(int d=0;d<c.pairs;++d)for(int n=count_arrivals(d,day),j=0;j<n;++j)newItem(d,day,j,day*DAY,true);
 }
 bool allowedPool(int from,int owner)const {return from==owner||c.pool==2||(c.pool==1&&from/2==owner/2);}
 // Pay transfer once per package and each distinct borrowing domain, not once per tick.
 bool borrow(Item&i,int dev,int at){
  int d=people[dev].domain;if(d==i.domain)return true;
  req(allowedPool(d,i.domain)&&i.approved,"illegal borrowed work");
  if(i.borrowRem[d]<0)i.borrowRem[d]=slots(c.context);
  if(!i.borrowHand[d]){
   int po=firstFree(ds[i.domain].po,at);
   if(po<0)return false;
   if(!ownReady(i,po,PO,CAT_BUILD,at)||!prepare(dev,CAT_BUILD,at))return false;
   worked(po,CAT_BUILD,at,HAND);worked(dev,CAT_BUILD,at,HAND);i.lastPO=po;i.borrowHand[d]=true;i.did=true;borrowedStarted++;return false;
  }
  if(i.borrowRem[d]>0){
   if(prepare(dev,CAT_BUILD,at)){worked(dev,CAT_BUILD,at,CONTEXT);i.borrowRem[d]--;i.did=true;}return false;
  }
  return true;
 }
 bool hasOwnBuild(int d,int at)const{
  for(int id:active){const auto&i=items[id];if(i.domain==d&&(ready(i,BUILD,at)||ready(i,CHECK,at)))return true;}return false;
 }
 void checks(const vector<int>& ordered,int at){
  for(int pass=0;pass<(c.pool?2:1);++pass)for(int id:ordered){
   auto&i=item(id);if(!ready(i,CHECK,at))continue;int po=firstFree(ds[i.domain].po,at);if(po<0)continue;
   // Owner first, then eligible borrowed worker provided their own ready build is not waiting.
   vector<int> candidates;for(int d=0;d<c.pairs;++d)if((pass==0?d==i.domain:d!=i.domain&&allowedPool(d,i.domain)&&!hasOwnBuild(d,at)))for(int p:ds[d].dev)if(available(p,at))candidates.push_back(p);
   for(int dev:candidates){
    if(!available(po,at)||i.did)break;
    if(!borrow(i,dev,at))continue;
    bool a=ownReady(i,po,PO,CAT_BUILD,at);bool b=ownReady(i,dev,DEV,CAT_BUILD,at);
    if(a&&b){worked(po,CAT_BUILD,at,JOINT);worked(dev,CAT_BUILD,at,JOINT);i.lastPO=po;i.lastDev=dev;if(people[dev].domain!=i.domain)i.borrowWorked=true;progress(i,2,at);break;}
   }
  }
 }
 void council(const vector<int>& ordered,int at){
  int slot=at%DAY,w=window[slot];if(w==0)return;
  if(w==4){for(int p:{orchId,archId})if(available(p,at)){charge(p,at,REVIEW);councilSetupUsed++;}else setupMiss++;return;}
  for(int id:ordered){
   auto&i=item(id);if(!ready(i,COUNCIL,at)||i.liveBooked)continue;auto&r=reviews[i.review];
   if(i.low&&w!=3){
    for(int v=0;v<2;++v){int p=v==0?orchId:archId;if(!(i.votes&(1<<v))&&available(p,at)){
      charge(p,at,REVIEW);i.votes|=1<<v;if(r.first<0)r.first=at;i.did=true;
    }}
    if(i.votes==3)finishReview(i,at+1);
   }else if(!i.low&&w!=2){
    if(slot+4>DAY||at+4>H)continue;
    bool win=true;for(int j=0;j<4;++j)if(window[slot+j]!=w||!available(orchId,at+j)||!available(archId,at+j))win=false;
    if(!win)continue;
    int po=-1;for(int p:ds[i.domain].po){bool all=true;for(int j=0;j<4;++j)if(!available(p,at+j))all=false;if(all){po=p;break;}}
    if(po<0)continue;
    if(!ownReady(i,po,PO,CAT_REVIEW,at))continue;
    for(int j=0;j<4;++j){charge(orchId,at+j,REVIEW);charge(archId,at+j,REVIEW);charge(po,at+j,REVIEW);}
    people[po].last=CAT_REVIEW;i.lastPO=po;i.presented=true;i.liveBooked=true;i.liveDone=at+4;i.did=true;r.first=at;
   }
  }
 }
 void poStage(const vector<int>&ordered,int at,Stage s,Cat cat,Use use){
  for(int id:ordered){auto&i=item(id);if(!ready(i,s,at))continue;int p=firstFree(ds[i.domain].po,at);if(p<0)continue;
   if(!ownReady(i,p,PO,cat,at))continue;
   worked(p,cat,at,use);i.lastPO=p;progress(i,2,at);
  }
 }
 bool canPOdiscover(int d,int at)const{for(int id:active){const auto&i=items[id];if(i.domain==d&&(ready(i,INTENT,at)||ready(i,PREP,at)||ready(i,EVIDENCE,at)||ready(i,FEEDBACK,at)||ready(i,EXCEPTION,at)))return true;}return false;}
 bool delegate(Item&i,int helper,int owner,int cat,int at){
  if(i.eligible<=0||i.did)return false;
  req(helper!=owner,"self delegation");
  if(i.handedAssist!=helper){
   if(!available(owner,at))return false;
   int rr=people[owner].role;
   bool a=ownReady(i,owner,rr,cat,at),b=prepare(helper,cat,at);
   if(!a||!b)return false;
   worked(owner,cat,at,HAND);worked(helper,cat,at,HAND);
   i.handedAssist=helper;i.did=true;return true;
  }
  if(!prepare(helper,cat,at))return false;
  worked(helper,cat,at,HELP);assistSlots++;
  int rate=c.assist_eff<.75?1:2;
  progress(i,min(i.eligible,rate),at);return true;
 }
 void poHelpBuild(const vector<int>&ordered,int at){
  if(c.assist!=2)return;
  for(int d=0;d<c.pairs;++d){if(canPOdiscover(d,at))continue;int p=firstFree(ds[d].po,at);if(p<0)continue;
   for(int id:ordered){auto&i=item(id);if(i.domain!=d||!ready(i,BUILD,at)||i.eligible<=0)continue;
    int dev=firstFree(ds[d].dev,at);if(i.handedAssist!=p&&dev<0)continue;if(dev<0)dev=ds[d].dev[0];
    if(delegate(i,p,dev,CAT_BUILD,at)||!available(p,at))break;
   }
  }
 }
 void builds(const vector<int>&ordered,int at){
  for(int pass=0;pass<(c.pool?2:1);++pass)for(int offset=0;offset<c.pairs;++offset){int d=(at+offset)%c.pairs;for(int dev:ds[d].dev){
   if(!available(dev,at))continue;
   for(int id:ordered){
    auto&i=item(id);
    if(!available(dev,at))break;
    if(!ready(i,BUILD,at))continue;
    if(pass==0?i.domain!=d:i.domain==d||!allowedPool(d,i.domain))continue;
    if(!borrow(i,dev,at)){if(!available(dev,at))break;continue;}
    if(!ownReady(i,dev,DEV,CAT_BUILD,at)){if(!available(dev,at))break;continue;}
    if(i.firstBuild<0){i.firstBuild=at;readyBuildWait.push_back((at-i.buildReady)/double(DAY));}
    if(i.lastBuildDomain>=0&&i.lastBuildDomain!=d)interruptions++;
    i.lastBuildDomain=d;i.lastDev=dev;if(d!=i.domain)i.borrowWorked=true;
    worked(dev,CAT_BUILD,at,BUILDLAB);progress(i,(d!=i.domain&&c.borrow_eff<.75)?1:2,at);
   }
  }}
 }
 void devHelp(const vector<int>&ordered,int at){
  if(c.assist==0)return;
  for(int d=0;d<c.pairs;++d){int dev=firstFree(ds[d].dev,at);if(dev<0)continue;
   // No own build was actually executable by this Developer after the prior scheduler.
   for(int id:ordered){auto&i=item(id);if(i.domain!=d||i.eligible<=0||(!(ready(i,PREP,at)||ready(i,EVIDENCE,at)||ready(i,FEEDBACK,at))))continue;
    int po=firstFree(ds[d].po,at);if(i.handedAssist!=dev&&po<0)continue;if(po<0)po=ds[d].po[0];
    int cat=i.stage==FEEDBACK?CAT_FEEDBACK:CAT_DISC;
    if(delegate(i,dev,po,cat,at)||!available(dev,at))break;
   }
  }
 }
 void discovery(const vector<int>&ordered,int at){
  // Oldest feasible across Intent/preparation/evidence, not a phase relay.
  for(int id:ordered){auto&i=item(id);if(!(ready(i,INTENT,at)||ready(i,PREP,at)||ready(i,EVIDENCE,at)))continue;int p=firstFree(ds[i.domain].po,at);if(p<0)continue;
   if(!ownReady(i,p,PO,CAT_DISC,at))continue;
   worked(p,CAT_DISC,at,DISC);i.lastPO=p;progress(i,2,at);
  }
 }
 void shared(const vector<int>&ordered,int at){
  if(orchLeft>0&&window[at%DAY]==0&&available(orchId,at))for(int id:ordered){auto&i=item(id);if(ready(i,ASSIGN,at)){charge(orchId,at,DISC);orchLeft--;orchActual[at/DAY]++;progress(i,2,at);break;}}
  // Platform allocations are equivalent staffed service slots; at most ceil(budget/28)
  // simultaneously. Reserve capacity over the whole 8h clock, with per-day total budget.
  int workers=(platBudget+27)/28,n=min(platLeft,workers);for(int id:ordered){if(n==0)break;auto&i=item(id);if(ready(i,RELEASE,at)){platformUse[at]++;platLeft--;n--;progress(i,2,at);}}
 }
 void inventory() {
  int up=0,wip=0;for(auto&z:ds){up+=z.upstream.size();wip+=z.wip;for(int id:z.upstream)upstreamAgeIntegral+=(t-items[id].arrival)/double(DAY);}
  upstreamIntegral+=up;wipIntegral+=wip;
 }
 void diagnose(const vector<int>&ordered,int at){
  for(int id:ordered){
   auto&i=item(id);if(i.enter>at||i.stage==DONE||i.stage==DISCARD)continue;
   if(isExternal(i.stage)){if(i.ready>at)externalTime[i.stage]++;continue;}
   if(i.did||i.liveBooked||i.ready>at)continue;
   stageWait[i.stage]++;waitingIntegral++;
   array<bool,NR> r{};bool p=firstFree(ds[i.domain].po,at)>=0,d=firstFree(ds[i.domain].dev,at)>=0;
   switch(i.stage){
    case ASSIGN:r[ORCH]=1;break;
    case INTENT:case PREP:case EVIDENCE:case FEEDBACK:case EXCEPTION:r[PO]=1;break;
    case BUILD:r[DEV]=1;break;
    case CHECK:r[PO]=!p;r[DEV]=!d;if(p&&d)r[PO]=r[DEV]=1;break;
    case COUNCIL:r[CO]=1;if(!i.low&&!p)r[PO]=1;break;
    case RELEASE:r[PLAT]=1;break;
    default:break;
   }
   int count=0;for(bool x:r)count+=x;if(!count)continue;
   for(int j=0;j<NR;++j)if(r[j]){double n=1./count;block[j]+=n;stageBlock[i.stage][j]+=n;if(at>=H-5*DAY)tail[j]+=n;}
  }
 }
 void strictCheck(int at)const{
  vector<int> pre(c.pairs),up(c.pairs),rel(c.pairs),disc(c.pairs);
  for(auto&i:items){
   if(isPre(i.stage))pre[i.domain]++;
   if(i.stage==UP)up[i.domain]++;
   if(i.release>=0){rel[i.domain]++;req(i.checked&&i.approved,"release without gate");}
   if(i.discard>=0){disc[i.domain]++;req(i.release<0&&!i.approved,"discard released");}
   req(i.rem>=0,"negative remaining");
  }
  for(int d=0;d<c.pairs;++d){
   req(ds[d].wip==pre[d]&&ds[d].upstream.size()==(size_t)up[d]&&ds[d].released==rel[d]&&ds[d].discarded==disc[d],"item conservation");
   req(c.wip==0||pre[d]<=c.wip,"WIP violation");
  }
  for(auto&p:people)if(at<H)req(p.attend[at]||p.use[at]==0,"absent person charged");
 }
 void run(bool strict=false){
  for(t=0;t<H;++t){
   externalTransitions(t);
   if(t>0&&t%WEEK==0){int w=t/WEEK-1;int up=0,wip=0,released=0,discarded=0;for(auto&d:ds){up+=d.upstream.size();wip+=d.wip;released+=d.released;discarded+=d.discarded;}snaps[w]={up,wip,released,discarded};}
   if(t%DAY==0)dayStart(t/DAY);
   admit(t);inventory();
   vector<int> ordered=active;sort(ordered.begin(),ordered.end(),[&](int a,int b){return oldest(a,b);});
   checks(ordered,t);council(ordered,t);poStage(ordered,t,EXCEPTION,CAT_RELEASE,REL);
   if(!c.priority)poStage(ordered,t,FEEDBACK,CAT_FEEDBACK,FEED);
   poHelpBuild(ordered,t);builds(ordered,t);devHelp(ordered,t);discovery(ordered,t);
   if(c.priority)poStage(ordered,t,FEEDBACK,CAT_FEEDBACK,FEED);
   shared(ordered,t);diagnose(ordered,t);
   if(strict)strictCheck(t);
  }
  externalTransitions(H);strictCheck(H);
  // Endpoint includes completions at exactly H (scheduled live/auto completions).
  int up=0,wip=0,released=0,discarded=0;for(auto&d:ds){up+=d.upstream.size();wip+=d.wip;released+=d.released;discarded+=d.discarded;}snaps[NW-1]={up,wip,released,discarded};
  int sumR=accumulate(weekly.begin(),weekly.end(),0);req(sumR==released,"weekly release conservation");
  for(int day=0;day<c.days;++day){int sum=0;for(int j=0;j<DAY;++j)sum+=platformUse[day*DAY+j];req(sum<=platBudget&&orchActual[day]<=orchBudget,"shared capacity violation");}
  set<U> ids;for(auto&i:items)req(ids.insert(i.id).second,"candidate identifier collision");
 }
 static void csvnum(ostream&o,double x){if(isfinite(x))o<<setprecision(10)<<x;}
 static void row(ostream&o,const string&id,U seed,const MetricRow&r){o<<id<<","<<seed;for(double x:r.vals){o<<",";csvnum(o,x);}o<<"\n";}
 static void header(ostream&o,const MetricRow&r){o<<"config_id,seed";for(auto&n:r.names)o<<","<<n;o<<"\n";}
 MetricRow metrics() const {
  MetricRow z;int rel=0,ext=0,disc=0,up=0,wi=0,arr=0,fol=0,mature=0,mrel=0,mdisc=0,post=0;vector<double> lead,leadExt,ages,upages,admitages;array<int,2> due{},late{},pend{},pendLate{},early{};array<vector<double>,2> waits,pendage,queuewait;
  for(auto&d:ds){rel+=d.released;ext+=d.externalReleased;disc+=d.discarded;up+=d.upstream.size();wi+=d.wip;arr+=d.arrived;fol+=d.follow;}
  for(auto&i:items){
   if(i.release>=0){lead.push_back((i.release-i.arrival)/double(DAY));if(i.external)leadExt.push_back(lead.back());if(i.stage==OBSERVE||i.stage==FEEDBACK)post++;}
   if(i.stage==UP||isPre(i.stage)){double a=(H-i.arrival)/double(DAY);ages.push_back(a);(i.stage==UP?upages:admitages).push_back(a);}
   if(i.external&&i.arrival+20*DAY<=H){mature++;if(i.release>=0&&i.release<=i.arrival+20*DAY)mrel++;else if(i.discard>=0&&i.discard<=i.arrival+20*DAY)mdisc++;}
  }
  req(arr+fol==rel+disc+up+wi,"terminal candidate conservation");
  for(auto&r:reviews){int k=r.tier-1,deadline=r.start+(k?5:1)*DAY;if(deadline<=H){due[k]++;if(r.complete<0||r.complete>deadline)late[k]++;}else if(r.complete>=0)early[k]++;
   if(r.first>=0)queuewait[k].push_back((r.first-r.start)/double(DAY));
   if(r.complete>=0)waits[k].push_back((r.complete-r.start)/double(DAY));else{pend[k]++;pendLate[k]+=deadline<=H;pendage[k].push_back((H-r.start)/double(DAY));}}
  z.put("pairs",c.pairs);z.put("horizon_days",c.days);z.put("external_arrivals",arr);z.put("feedback_arrivals",fol);z.put("releases",rel);z.put("external_releases",ext);z.put("feedback_releases",rel-ext);z.put("discarded",disc);z.put("end_upstream",up);z.put("end_wip",wi);z.put("end_post_release",post);z.put("end_unfinished",up+wi);z.put("average_upstream",upstreamIntegral/H);z.put("average_admitted_wip",wipIntegral/H);z.put("average_total_inventory",(upstreamIntegral+wipIntegral)/H);z.put("average_staff_waiting",waitingIntegral/H);z.put("upstream_card_day_age_mean",divide(upstreamAgeIntegral,upstreamIntegral));z.put("end_queue_age_p90",quant(ages,.9));z.put("end_upstream_age_p90",quant(upages,.9));z.put("end_admitted_age_p90",quant(admitages,.9));
  z.put("lead_completed_count",leadExt.size());z.put("lead_completed_p50",quant(leadExt,.5));z.put("lead_completed_p90",quant(leadExt,.9));z.put("lead_all_completed_mean",avg(lead));z.put("mature_count",mature);z.put("mature_released",mrel);z.put("mature_discarded",mdisc);z.put("mature_incomplete",mature-mrel-mdisc);z.put("mature_release_fraction",divide(mrel,mature));z.put("mature_discard_fraction",divide(mdisc,mature));z.put("mature_incomplete_fraction",divide(mature-mrel-mdisc,mature));z.put("ready_build_wait_p90",quant(readyBuildWait,.9));
  for(int k=0;k<2;k++){string p=k?"tier2_":"tier1_";z.put(p+"due",due[k]);z.put(p+"late",late[k]);z.put(p+"late_fraction",divide(late[k],due[k]));z.put(p+"pending",pend[k]);z.put(p+"pending_overdue",pendLate[k]);z.put(p+"early_not_due",early[k]);z.put(p+"completed",waits[k].size());z.put(p+"decision_lead_p50",quant(waits[k],.5));z.put(p+"decision_lead_p90",quant(waits[k],.9));z.put(p+"pending_age_p90",quant(pendage[k],.9));z.put(p+"first_service_wait_p50",quant(queuewait[k],.5));z.put(p+"first_service_wait_p90",quant(queuewait[k],.9));}
  z.put("council_reserved_hours",councilReserved/4.);z.put("council_setup_hours",councilSetupUsed/4.);z.put("overflow_days",adaptiveDays);z.put("orchestrator_reserved_coord_hours",orchBudget*c.days/4.);z.put("platform_reserved_hours",platBudget*c.days/4.);z.put("platform_used_hours",accumulate(platformUse.begin(),platformUse.end(),0)/4.);z.put("orchestrator_used_coord_hours",accumulate(orchActual.begin(),orchActual.end(),0)/4.);
  z.put("orchestrator_vote_hours",count(people[orchId].use.begin(),people[orchId].use.end(),REVIEW)/4.);z.put("architect_vote_hours",count(people[archId].use.begin(),people[archId].use.end(),REVIEW)/4.);
  for(int r=0;r<NR;++r){z.put(string("blocked_")+RESOURCE[r]+"_h",block[r]/4);z.put(string("tail_blocked_")+RESOURCE[r]+"_h",tail[r]/4);}
  auto dom=[&](const array<double,NR>&a){return *max_element(a.begin(),a.end())>0?int(max_element(a.begin(),a.end())-a.begin()):-1;};z.put("dominant_resource",dom(block));z.put("tail_dominant_resource",dom(tail));
  for(int s=ASSIGN;s<=FEEDBACK;++s){z.put(string("staff_wait_")+STAGE[s]+"_h",stageWait[s]/4);z.put(string("external_wait_")+STAGE[s]+"_h",externalTime[s]/4);for(int r=0;r<NR;++r)z.put(string("blocked_")+STAGE[s]+"_"+RESOURCE[r]+"_h",stageBlock[s][r]/4);}
  double allAtt=0;
  vector<double> domainOutputs;for(auto&d:ds)domainOutputs.push_back(d.released);z.put("worst_domain_releases",*min_element(domainOutputs.begin(),domainOutputs.end()));z.put("domain_releases_p90",quant(domainOutputs,.9));
  for(int role=0;role<2;++role){
   string p=role==PO?"po_":"dev_";array<long long,NU> use{};long long att=0;vector<double> occup,hours;int zero=0,high=0,peopleN=0;double gaps=0,uncoveredHours=0,maxGap=0;
   for(int pid=0;pid<orchId;++pid){auto&a=people[pid];if(a.role!=role)continue;peopleN++;
    for(int w=0;w<NW;++w){int a1=0,u1=0;for(int tt=w*WEEK;tt<min(H,(w+1)*WEEK);++tt)if(a.attend[tt]){++att;++a1;auto k=a.use[tt];use[k]++;u1+=k!=FREE&&k!=PROTECTED;}if(a1==0)zero++;else{occup.push_back(u1/double(a1));hours.push_back(u1/4.);high+=u1*10>=a1*9;}}
   }
   for(auto&d:ds){const auto&is=role==PO?d.po:d.dev;int gap=0;for(int day=0;day<c.days;++day){int cov=0;for(int j=0;j<DAY;++j){bool ok=false;for(int p2:is)if(people[p2].attend[day*DAY+j])ok=true;cov+=ok;}if(cov==0){gaps++;gap++;maxGap=max(maxGap,(double)gap);}else gap=0;uncoveredHours+=(DAY-cov)/4.;}}
   allAtt+=att/4.;z.put(p+"people",peopleN);z.put(p+"attended_hours",att/4.);double occupied=att-use[FREE]-use[PROTECTED];z.put(p+"occupied_hours",occupied/4.);z.put(p+"busy_fraction",divide(occupied,att));z.put(p+"attended_weeks",occup.size());z.put(p+"zero_attendance_weeks",zero);z.put(p+"high_weeks",high);z.put(p+"high_fraction",divide(high,occup.size()));z.put(p+"individual_week_hours_mean",avg(hours));z.put(p+"individual_week_hours_p90",quant(hours,.9));z.put(p+"individual_week_occup_p50",quant(occup,.5));z.put(p+"individual_week_occup_p90",quant(occup,.9));z.put(p+"uncovered_days_per_domain",gaps/c.pairs);z.put(p+"uncovered_hours_per_domain",uncoveredHours/c.pairs);z.put(p+"max_uncovered_days",maxGap);for(int k=0;k<NU;++k)z.put(p+USENAME[k]+"_hours",use[k]/4.);
  }
  z.put("total_pair_attended_hours",allAtt);z.put("total_reserved_shared_hours",(councilReserved+c.days*(orchBudget+platBudget))/4.);z.put("releases_per_pair",rel/double(c.pairs));z.put("releases_per_attended_plus_reserved_hour",divide(rel,allAtt+(councilReserved+c.days*(orchBudget+platBudget))/4.));
  z.put("borrowed_releases",borrowedReleases);z.put("borrowed_release_fraction",divide(borrowedReleases,rel));z.put("borrowed_handoffs",borrowedStarted);z.put("build_worker_domain_changes",interruptions);z.put("async_handover_fallbacks",asyncFallbacks);z.put("assistance_hours",assistSlots/4.);z.put("unserved_fixed_h",fixedMiss/4.);z.put("unserved_handoff_h",handoffMiss/4.);z.put("unserved_doc_h",docMiss/4.);z.put("unserved_repair_h",repairMiss/4.);z.put("unserved_maintenance_h",maintMiss/4.);z.put("unserved_protection_h",protectedMiss/4.);z.put("extra_pair_hours",extraPairSlots/4.);z.put("realized_prep_h_mean",divide(realizedPrepSlots/4.,np));z.put("realized_evidence_h_mean",divide(realizedEvidenceSlots/4.,ne));z.put("realized_build_h_mean",divide(realizedBuildSlots/4.,nb));
  for(int w=0;w<24;++w){string p="week"+to_string(w+1)+"_";if(w<NW){z.put(p+"releases",weekly[w]);z.put(p+"upstream",snaps[w][0]);z.put(p+"wip",snaps[w][1]);z.put(p+"cumulative_releases",snaps[w][2]);z.put(p+"discarded",snaps[w][3]);}else for(string n:{"releases","upstream","wip","cumulative_releases","discarded"})z.put(p+n,numeric_limits<double>::quiet_NaN());}
  // Direct payroll ratios relative to one full-salary PO and Dev per domain; additional service hours separate.
  for(double ratio:{.8,1.,1.2}){string p=ratio==.8?"08":ratio==1?"10":"12";int pn=ds[0].po.size(),dn=ds[0].dev.size();double ph=pn==1?c.week_hours:pn*(c.roster==1||c.roster==3?17.5:21.),dh=dn==1?c.week_hours:dn*(c.roster==3?17.5:21.);z.put("fullpay_ratio_"+p,(pn*ratio+dn)/(ratio+1));z.put("prorata_ratio_"+p,(ph*ratio+dh)/(35*(ratio+1)));}
  return z;
 }
 void domainRows(ostream&o)const{
  for(int d=0;d<c.pairs;++d){auto&z=ds[d];vector<double> age,lead;int mature=0,mrel=0,mdisc=0;
   for(auto&i:items)if(i.domain==d){if(i.stage==UP||isPre(i.stage))age.push_back((H-i.arrival)/double(DAY));if(i.external&&i.release>=0)lead.push_back((i.release-i.arrival)/double(DAY));if(i.external&&i.arrival+20*DAY<=H){mature++;if(i.release>=0&&i.release<=i.arrival+20*DAY)mrel++;else if(i.discard>=0&&i.discard<=i.arrival+20*DAY)mdisc++;}}
   o<<c.id<<","<<seed<<","<<d<<","<<z.arrived<<","<<z.follow<<","<<z.released<<","<<z.externalReleased<<","<<z.discarded<<","<<z.upstream.size()<<","<<z.wip<<","<<mature<<","<<mrel<<","<<mdisc<<",";csvnum(o,quant(age,.9));o<<",";csvnum(o,quant(lead,.9));o<<"\n";
  }
 }
 void workerRows(ostream&o)const{
  for(int pid=0;pid<orchId;++pid){auto&p=people[pid];for(int w=0;w<NW;++w){int a=0,charged=0;array<int,NU> use{};for(int tt=w*WEEK;tt<min((w+1)*WEEK,H);++tt)if(p.attend[tt]){a++;use[p.use[tt]]++;charged+=p.use[tt]!=FREE&&p.use[tt]!=PROTECTED;}
   o<<c.id<<","<<seed<<","<<p.domain<<","<<RESOURCE[p.role]<<","<<p.partner<<","<<w+1<<","<<a<<","<<charged;for(auto n:use)o<<","<<n;o<<"\n";
  }}
 }
};
// Hand-worked toy and structural tests use tiny forced cases, never protocol seeds/configurations.
static void selftest(){
 int passed=0;
 auto ok=[&](bool v,const string& name){req(v,"TEST FAILED "+name);cout<<"PASS "<<name<<"\n";passed++;};
 Config c;c.toy=true;c.pairs=1;c.days=10;c.toy_count=1;c.toy_tier=1;c.toy_revision=0;c.no_feedback=true;c.no_exception=true;c.no_overhead=true;c.cv=0;c.discovery=1.5;c.build=1;c.agent=0;c.customer=0;c.dep=.25;c.wip=1;c.council=3;c.orch=1;
 Engine e(c,1);e.run(true);
 // Tick trace: assignment t=0; intent 1..8; prep 9..12; wait 13;
 // evidence 14..15; async review waits for day 2 at t=36; build at 37;
 // zero agent wait then 3 joint checks 38..40; automatic 1 slot -> release t=42.
 ok(e.items.size()==1&&e.items[0].release==42&&e.reviews[0].complete==37,"hand-calculated Tier1 release t42, both votes t36");
 ok(e.ds[0].released==1&&e.ds[0].wip==0&&e.items[0].approved&&e.items[0].checked,"conservation and approvals");
 ok(e.snaps[0][2]==e.weekly[0]&&e.snaps[1][2]==e.weekly[0]+e.weekly[1],"weekly cutoff accounting");
 Config overdue=c;overdue.days=5;overdue.council_setup=.25;overdue.policy=1;Engine ol(overdue,11);ol.run(true);
 auto mm=ol.metrics();auto value=[&](const string& n){for(size_t k=0;k<mm.names.size();++k)if(mm.names[k]==n)return mm.vals[k];throw runtime_error("missing metric");};
 ok(value("tier1_due")==1&&value("tier1_late")==1&&value("tier1_pending_overdue")==1&&value("releases")==0,"pending overdue counted with no gate bypass");
 Config c2=c;c2.toy_count=2;Engine e2(c2,2);e2.run(true);ok(e2.items[1].release>e2.items[0].release&&e2.items[1].arrival==0,"WIP keeps original arrival and sequential admission");
 c.toy_revision=1;Engine e3(c,3);e3.run(true);ok(e3.reviews.size()==3&&e3.items[0].discard>=0&&e3.ds[0].released==0,"three No-Go decisions discard without exposure");
 c.toy_revision=0;c.toy_tier=2;Engine e4(c,4);e4.run(true);ok(e4.items[0].release>=0&&e4.items[0].presented&&accumulate(e4.platformUse.begin(),e4.platformUse.end(),0)==2,"Tier2 synchronous review and two platform slots");
 ok(e4.reviews[0].complete-e4.reviews[0].first==4,"live meeting four continuous slots");
 // Direct structural borrowing test: handover plus 1h foreign context before work.
 Config b=c;b.pairs=2;b.pool=2;b.context=1;b.toy_count=0;Engine eb(b,5);eb.newItem(0,0,0,0,true);auto& i=eb.items[0];i.approved=true;int borrower=eb.ds[1].dev[0];
 for(int j=0;j<5;++j){i.did=false;ok(!eb.borrow(i,borrower,j),"borrow not ready at charge slot "+to_string(j));}
 ok(eb.borrow(i,borrower,5)&&count(eb.people[borrower].use.begin(),eb.people[borrower].use.end(),CONTEXT)==4,"borrowing exact context cost");
 ok(count(eb.people[eb.ds[0].po[0]].use.begin(),eb.people[eb.ds[0].po[0]].use.end(),HAND)==1,"borrowing joint handover paid");
 bool fail=false;try{eb.charge(borrower,0,BUILDLAB);}catch(...){fail=true;}ok(fail,"double-book deliberate failure");
 Config h=c;h.days=60;h.roster=4;h.toy_count=0;h.no_overhead=false;h.maintenance=0;h.hand=.75;h.mismatch=0;Engine eh(h,6);
 int p=eh.ds[0].po[0],q=eh.ds[0].po[1];
 ok(accumulate(eh.people[p].attend.begin(),eh.people[p].attend.end(),0)==12*84,"three-day roster exact 21h/wk");
 ok(count(eh.people[p].use.begin(),eh.people[p].use.end(),HAND)==36&&count(eh.people[q].use.begin(),eh.people[q].use.end(),HAND)==36,"overlapping handover paid by both partners");
 Config ha=h;ha.absence=2;Engine ea(ha,7);bool gap=false;for(int day=5;day<55;++day){bool cov=false;for(int j=0;j<DAY;++j)cov|=ea.people[p].attend[day*DAY+j]||ea.people[q].attend[day*DAY+j];if(!cov)gap=true;}ok(gap,"correlated leave can leave accountability uncovered");
 Config g=c;g.toy_count=0;g.toy_tier=1;g.policy=3;g.council_setup=.25;Engine es(g,8);es.dayStart(0);ok(es.councilReserved==24&&es.window[9]==4&&es.window[18]==4,"standing policy reserves 3h per voter and consumes setup slot");
 // Stable keyed exogenous arrivals, independent of policy, tested outside actual seed range.
 Config x;x.toy=false;x.pairs=2;Engine a(x,42);x.assist=2;x.pool=2;Engine b2(x,42);for(int day=0;day<5;++day)for(int d=0;d<2;++d)req(a.count_arrivals(d,day)==b2.count_arrivals(d,day),"unmatched arrivals");
 ok(true,"matched exogenous arrival draws independent of policy");
 cout<<"Tests passed: "<<passed<<" (no Phase 2 outcome configurations or seeds run)\n";
}
int main(int argc,char**argv){
 try {
  if(argc==2&&string(argv[1])=="--self-test"){selftest();return 0;}
  if(argc==2&&string(argv[1])=="--metric-schema"){Config c;c.toy=true;c.pairs=1;c.days=10;c.toy_count=0;Engine e(c,1);Engine::header(cout,e.metrics());return 0;}
  if(argc!=8||string(argv[1])!="--outcomes"){cerr<<"Usage: model --self-test OR model --outcomes configurations.csv start_index end_index seed_first seed_last output_prefix\n";return 2;}
  ifstream f(argv[2]);req(f.good(),"missing configurations");string line;getline(f,line);auto header=split(line);int start=stoi(argv[3]),end=stoi(argv[4]);U s0=stoull(argv[5]),s1=stoull(argv[6]);req(s0>=3101001&&s1<=3101100&&s0<=s1,"seed outside frozen schedule");
  string prefix=argv[7];ofstream out(prefix+".runs.csv"),domains(prefix+".domains.csv"),weeks(prefix+".workers.csv");req(out.good()&&domains.good()&&weeks.good(),"invalid output destination");
  domains<<"config_id,seed,domain,external_arrivals,feedback_arrivals,releases,external_releases,discarded,end_upstream,end_wip,mature_count,mature_released,mature_discarded,end_age_p90,lead_completed_p90\n";
  weeks<<"config_id,seed,domain,role,partner,week,attended_slots,occupied_slots";for(auto u:USENAME)weeks<<","<<u<<"_slots";weeks<<"\n";
  int index=-1;bool wrote=false;
  while(getline(f,line)){if(line.empty())continue;++index;if(index<start)continue;if(index>=end)break;Config c=Config::from(header,split(line));for(U s=s0;s<=s1;++s){
    Engine engine(c,s);engine.run();auto m=engine.metrics();if(!wrote){Engine::header(out,m);wrote=true;}Engine::row(out,c.id,s,m);engine.domainRows(domains);engine.workerRows(weeks);
   }
   cerr<<"finished "<<index<<" "<<c.id<<"\n";
  }
  req(wrote,"no configured outcomes");
  return 0;
 }catch(const exception&e){cerr<<"ERROR: "<<e.what()<<"\n";return 1;}
}
