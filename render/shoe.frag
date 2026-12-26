#version 330
uniform vec3 eye;
uniform int stage;
uniform float tm,gain,beam,age;
uniform sampler2D rnd;
uniform int wire;
in vec3 P,N,C,Q;
in vec2 st,spec;
in float visibility;
flat in int kind;
out vec4 frag;
const float tau=6.2831853;
float sat(float v){return clamp(v,0.,1.);}
float sq(float a){return a*a;}
vec3 bump(vec3 n,float h){
    vec3 dx=dFdx(P),dy=dFdy(P);
    vec3 r1=cross(dy,n),r2=cross(n,dx);
    float det=dot(dx,r1);
    vec3 grad=sign(det)*(dFdx(h)*r1+dFdy(h)*r2);
    return normalize(max(abs(det),1e-12)*n-grad);
}
// GGX area light approximation with broadened half vectors
vec3 studio(vec3 c,vec3 n,vec3 v,vec3 l,float r,float metallic){
    vec3 h=normalize(l+v);
    float nl=sat(dot(n,l)),nv=sat(dot(n,v)),nh=sat(dot(n,h));
    float a=sq(r),k=sq(r+1.)/8.;
    vec3 f=mix(vec3(.036),c,metallic);
    f+=(1.-f)*pow(1.-sat(dot(v,h)),5.);
    float d=a*a/sq(nh*nh*(a*a-1.)+1.);
    float g=1./(4.*mix(nv,1.,k)*mix(nl,1.,k));
    return nl*(c*(1.-metallic)*(1.-f)+f*d*g);
}
void main(){
    vec3 n=normalize(N),v=normalize(eye-P);
    if(dot(n,v)<0.)n=-n;
    vec3 c=C;
    float r=clamp(spec.x,.34,.92),m=spec.y;
    vec2 uv=st;
    vec2 planar=vec2(Q.x+.37*Q.z,Q.y+.82*Q.z);
    vec3 noise=texture(rnd,planar*.97).rgb-.5;
    float h=.00032*noise.r;
    float fiber=0.;
    if(kind==MESH||kind==LINING){
        vec2 g=uv*vec2(10.,12.);
        float lod=length(fwidth(g));
        vec2 b=fract(g+vec2(floor(g.y)*.5,0.))-.5;
        float hole=1.-smoothstep(.14,.36,length(b*vec2(1.,1.13)));
        hole=mix(hole,.173,smoothstep(.34,1.,lod));
        vec2 cord=tau*g*vec2(5.,4.);
        float yarn=.5*cos(cord.x+1.55*sin(cord.y))+.5*cos(cord.y+.83*cos(cord.x));
        yarn*=1.-smoothstep(.045,.17,lod);
        h+=.00104*yarn-.0036*hole;
        c*=.935-.84*hole+.23*yarn+.15*noise.g;
        fiber=.18;
    }else if(kind==LACE){
        vec2 g=uv*40.;
        float yarn=sin(tau*(g.x+g.y))*.5+sin(tau*(g.x-g.y))*.5;
        yarn*=1.-smoothstep(.15,.83,length(fwidth(g)));
        h+=.00049*yarn;c*=.94+.14*yarn+.17*noise.b;fiber=.24;
    }else if(kind==CHALK||kind==STONE){
        float cell=texture(rnd,planar*.31).g-.5;
        float bubbles=texture(rnd,planar*4.3).r-.5;h+=.00016*bubbles;c*=1.+.118*bubbles;
        h+=.00042*noise.g+.00052*cell;
        c*=1.+.092*noise.b+.042*cell;
    }else if(kind==RUBBER||kind==EMBER){
        h+=.00089*noise.b;
        c*=.94+.26*noise.g;
    }else if(kind==CARBON){
        vec2 g=Q.xz*86.;
        float twill=mod(floor(g.x)+floor(g.y),2.);
        h+=.00056*twill;
        c*=.78+.65*twill;
    }
    n=bump(n,h);
    float ao=pow(.115+.885*visibility,1.53);
    float back=pow(1.-sat(dot(n,v)),3.);
    vec3 key=normalize(vec3(-.92+.40*sin(tm*1.52),1.06,.16));
    vec3 rim=normalize(vec3(.6,.65,-1.));
    float spot=exp(-sq((Q.x-beam)*1.47));
    float energy=stage==0?gain+2.36*spot:stage==1?(tm>=7.?.89:.37)+1.63*spot:1.;
    if(stage==4)energy=.62+.65*abs(sin(tm*3.14159));
    vec3 lo=vec3(.043,.047,.056)+(.065+.056*n.y)*vec3(1.,.981,.92);
    vec3 lit=lo*c+studio(c,n,v,key,r,m)*1.11;
    lit+=studio(c,n,v,normalize(vec3(.81,-.12,.47)),r,m)*vec3(.178,.183,.185);
    if(stage==1&&tm>=7.)lit+=studio(c,n,v,normalize(vec3(-.2,-.92,.5)),.53,m)*1.5+c*.19;
    if(stage==5)lit+=c*.045;
    lit*=energy;
    float falloff=1.-.42*smoothstep(-.8,1.5,Q.x);
    lit*=falloff;
    lit+=studio(c,n,v,rim,max(r*.71,.33),m)*vec3(1.26,1.32,1.44);
    lit+=back*(fiber+.14)*(.4+.6*sat(dot(n,rim)));
    float pulse=stage==3||stage==4?exp(-max(0.,age)*5.)*step(0.,age):0.;
    vec3 hot=vec3(1.,.107,.009);
    if(stage==0||stage==3||stage==4){
        lit+=hot*(.24+.78*pulse)*studio(c,n,v,normalize(vec3(1.,-.3,-.56)),.47,m);
        lit+=hot*pulse*exp(-P.y*4.)*(.23+c);
    }
    if(stage==0)lit*=.011+smoothstep(.32,1.54,tm);
    lit*=ao;
    float exposure=stage==5?.74:stage==1?.55:stage==0?.58:.76;
    lit*=exposure;
    if(C.r>4.*C.g)lit*=vec3(1.55,.915,.8);
    if(wire==1)lit=vec3(.025,.027,.029)*(.55+.55*ao);
    if(wire==2)lit=vec3(.68,.216,.038);
    frag=vec4(lit,gl_FragCoord.w);
}
