#include <gz/sim/System.hh>
#include <gz/sim/Link.hh>
#include <gz/sim/Model.hh>
#include <gz/sim/World.hh>
#include <gz/sim/Util.hh>
#include <gz/plugin/Register.hh>
#include <gz/transport/Node.hh>
#include <gz/msgs/entity_factory.pb.h>
#include <gz/msgs/boolean.pb.h>
#include <gz/msgs/vector3d.pb.h>
#include <gz/msgs/twist.pb.h>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdlib>
#include <mutex>
#include <map>
#include <random>
#include <array>
#include <iostream>
using namespace gz;
using namespace gz::sim;
using V=math::Vector3d;
using P=math::Pose3d;
using Q=math::Quaterniond;
double ease(double x){x=std::clamp(x,0.,1.);return x*x*(3-2*x);}
class Flight : public System,public ISystemConfigure,public ISystemPreUpdate {
  Link body;
  World stage;
  std::map<std::string,Model> actors;
  V goal{0,0,2.65},cmd;
  double yaw=0,turn=0,start=-100,epoch=0;
  bool carried=false;
  std::mt19937 rng{std::random_device{}()};
  std::array<int,5> bag{0,1,2,3,4};
  int next=5, shade=-1;
  void pick(){
    if(next==5){
      std::shuffle(bag.begin(),bag.end(),rng);
      if(bag[0]==shade)std::swap(bag[0],bag[1]);
      next=0;
    }
    shade=bag[next++];
  }
  std::mutex guard;
  std::chrono::steady_clock::time_point last;
  std::atomic<bool> gift{false},home{false},tour{false};
  transport::Node bus;
  transport::Node::Publisher position,receipt;
  void steer(const msgs::Twist &v){
    std::lock_guard<std::mutex> g(guard);
    V p(v.linear().x(),v.linear().y(),v.linear().z());
    if(!p.IsFinite()||!std::isfinite(v.angular().z()))return;
    cmd=p;turn=std::clamp(v.angular().z(),-1.8,1.8);
    if(cmd.Length()>9)cmd=cmd.Normalized()*9;
    last=std::chrono::steady_clock::now();
    if(cmd.Length()>.001||std::abs(turn)>.001)tour=false;
  }
  void drop(const msgs::Boolean &v){if(v.data())gift=true;}
  void reset(const msgs::Boolean &v){if(v.data())home=true;}
  void orbit(const msgs::Boolean &v){tour=v.data();}
  void put(EntityComponentManager &ecm,const std::string &key,const P &pose){
    if(!actors.count(key)){
      auto id=stage.ModelByName(ecm,key);
      if(id==kNullEntity)return;
      actors.emplace(key,Model(id));
    }
    actors.at(key).SetWorldPoseCmd(ecm,pose);
  }
  void release(const P &world){
    const char *file=std::getenv("SANTA_GIFT");
    if(!file)return;
    msgs::EntityFactory req;
    req.set_sdf_filename(std::string(file)+std::to_string(shade)+".sdf");req.set_allow_renaming(true);
    auto p=req.mutable_pose()->mutable_position();
    p->set_x(world.Pos().X());p->set_y(world.Pos().Y());p->set_z(world.Pos().Z());
    auto q=req.mutable_pose()->mutable_orientation();
    q->set_w(world.Rot().W());q->set_z(world.Rot().Z());
    std::function<void(const msgs::Boolean &,const bool)> cb=[pub=receipt](const msgs::Boolean &r,bool ok) mutable {
      msgs::Boolean response;response.set_data(ok&&r.data());pub.Publish(response);
    };
    if(!bus.Request("/world/winter/create",req,cb)){msgs::Boolean fail;receipt.Publish(fail);}
  }
 public:
  void Configure(const Entity &e,const std::shared_ptr<const sdf::Element>&, EntityComponentManager &ecm,EventManager &) override{
    stage=World(worldEntity(ecm));
    body=Link(Model(e).LinkByName(ecm,"body"));
    body.EnableVelocityChecks(ecm);
    position=bus.Advertise<msgs::Vector3d>("/santa/position");
    receipt=bus.Advertise<msgs::Boolean>("/santa/receipt");
    bus.Subscribe("/santa/cmd_vel",&Flight::steer,this);
    bus.Subscribe("/santa/gift",&Flight::drop,this);
    bus.Subscribe("/santa/home",&Flight::reset,this);
    bus.Subscribe("/santa/tour",&Flight::orbit,this);
  }
  void PreUpdate(const UpdateInfo &info,EntityComponentManager &ecm) override{
    if(info.paused)return;
    auto vel=body.WorldLinearVelocity(ecm);if(!vel)return;
    auto pos=worldPose(body.Entity(),ecm).Pos();
    const double t=std::chrono::duration<double>(info.simTime).count();
    const double dt=std::chrono::duration<double>(info.dt).count();
    if(home.exchange(false)){goal.Set(0,0,2.65);yaw=0;tour=false;}
    V drive;double rate=0;
    {std::lock_guard<std::mutex> g(guard);
     if(std::chrono::duration<double>(std::chrono::steady_clock::now()-last).count()<.34){drive=cmd;rate=turn;}}
    if(tour){
      const double u=(t-epoch)*.30;
      // Fly down the boulevard, rise above the roofs and return to the square.
      goal.Set(1.4*std::sin(2*u),-12*std::sin(u),3.1+5.5*(1-std::cos(u)));
      yaw=.37*std::sin(u);
    }else{
      epoch=t;yaw+=rate*dt;
      goal+=Q(0,0,yaw).RotateVector(V(-drive.Y(),-drive.X(),drive.Z()))*dt;
      goal.Set(std::clamp(goal.X(),-32.,32.),std::clamp(goal.Y(),-35.,35.),std::clamp(goal.Z(),1.65,30.));
      // Envelope keeps the team above the houses outside the central boulevard.
      if(std::abs(goal.X())>1.85)goal.Z()=std::max(goal.Z(),10.5);
    }
    auto accel=(goal-pos)*10.-(*vel)*6.;
    if(accel.Length()>11)accel=accel.Normalized()*11.;
    body.AddWorldForce(ecm,(accel+V(0,0,9.81))*10.);
    if(info.iterations%24==0){
      msgs::Vector3d out;out.set_x(pos.X());out.set_y(pos.Y());out.set_z(pos.Z());position.Publish(out);
    }
    if(info.iterations%6)return;
    if(gift.exchange(false)&&t-start>2.55){start=t;pick();carried=true;}
    P base(pos,Q(0,0,yaw));
    put(ecm,"Santa",base);
    const double a=t-start;
    double lift=ease(a/.37)*(1-ease((a-1.22)/.46));
    double reach=ease((a-1.22)/.55)*(1-ease((a-1.94)/.59));
    Q rot=Q(0,(-.22+.52*std::sin((a-.36)*10.8))*lift,0)*Q(0,0,-.79*reach)*Q(-1.08*lift+.22*reach,0,0);
    V elbow(-.4698,-.237,.83308);
    put(ecm,"Wave",base*P(elbow,rot));
    V tip=elbow+rot.RotateVector(V(-.146,-.312,.094));
    const P box=base*P(tip+V(-.183,-.045,.168),Q::Identity);
    if(carried&&a>=1.84){release(box);carried=false;}
    if(shade>=0)put(ecm,"InHand"+std::to_string(shade),carried&&a>1.28?box:P(0,0,-40,0,0,0));
    for(int side:{-1,1}){
      std::string name=side<0?"Port":"Starboard";
      double stride=t*6.7+side*1.19;
      V origin(side*.74,-2.91+.035*std::cos(stride),-.36+.083*std::sin(stride));
      P deer(origin,Q(.085*std::cos(stride),.028*std::sin(stride),0));
      put(ecm,name,base*deer);
      put(ecm,name+"fore",base*deer*P(0,-.126*.92,.535*.92,-.48+.54*std::sin(stride),0,0));
      put(ecm,name+"hind",base*deer*P(0,.484*.92,.535*.92,.51-.54*std::sin(stride+.43),0,0));
      V head=deer.CoordPositionAdd(V(0,-.17,.80));
      V end(.415*side,-.83,.38);
      Q line;line.SetFrom2Axes(V::UnitZ,head-end);
      put(ecm,name+"rein",base*P((head+end)*.5,line));
    }
  }
};
GZ_ADD_PLUGIN(Flight,gz::sim::System,gz::sim::ISystemConfigure,gz::sim::ISystemPreUpdate)

class Flurry : public System, public ISystemConfigure, public ISystemPreUpdate {
  Model model;
 public:
  void Configure(const Entity &e,const std::shared_ptr<const sdf::Element>&,
                 EntityComponentManager &,EventManager &) override { model=Model(e); }
  void PreUpdate(const UpdateInfo &info,EntityComponentManager &ecm) override {
    if(info.paused || info.iterations%12)return;
    double t=std::chrono::duration<double>(info.simTime).count();
    model.SetWorldPoseCmd(ecm, math::Pose3d(.45*std::sin(.67*t),.2*std::cos(t),-std::fmod(t*.68,4.),0,0,0));
  }
};
GZ_ADD_PLUGIN(Flurry,gz::sim::System,gz::sim::ISystemConfigure,gz::sim::ISystemPreUpdate)
