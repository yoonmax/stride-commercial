#version 330
in vec2 uv;
out vec4 frag;
uniform mat4 inv;
uniform vec3 eye;
uniform vec4 pose;
uniform float age,tm;
uniform int stage,wire;
uniform sampler2D rnd;
float sq(float a){return a*a;}
void main(){
    vec2 q=uv-.5;
    vec4 far=inv*vec4(2.*q,1.,1.);
    vec3 ray=normalize(far.xyz/far.w-eye);
    float d=-eye.y/min(-.0001,ray.y);
    vec2 p=eye.xz+ray.xz*d;
    vec3 orange=vec3(1.,.095,.004);
    vec3 col=vec3(.006,.007,.008);
    if(stage==5){
        float window=smoothstep(-.39,.12,q.x-.38*q.y)+.11*smoothstep(.10,.12,q.x-.38*q.y);
        float sky=.67+.198*window+.12*(1.-uv.y);
        float pool=exp(-.85*sq(p.x-.19)-3.*sq(p.y+.12));
        float shadow=exp(-1.04*sq(p.x-.07)-9.*sq(p.y));
        col=vec3(1.02,1.,.95)*sky*(1.-(.38*pool+.34*shadow)*smoothstep(0.,.06,-ray.y));
    }else if(stage==2||stage==1){
        float light=exp(-3.8*sq(q.x-.2)-2.*sq(q.y-.29));
        col+=vec3(.024,.027,.029)*light;
    }else if(stage==0){
        col=vec3(.002,.003,.004)+vec3(.017,.021,.027)*exp(-6.*dot(q,q));
        float u=max(0.,age);
        float energy=exp(-3.*u)*smoothstep(.14,.28,tm);
        col+=energy*orange*(.31*exp(-16.*dot(q,q))+.65*exp(-abs(q.y-.116*q.x)*140.));
    }else{
        float speed=stage==4?7.2:0.;
        float t=(tm-.158*sin(6.2831853*(tm-.58)))*speed;
        float glow=exp(-3.2*max(0.,age))*step(0.,age);
        vec3 wall=vec3(.012,.014,.017)*exp(-2.*sq(q.y-.17));
        if(stage==4 && tm>=28. && tm<30.)wall=orange*.92;
        vec3 floorCol=vec3(.019,.022,.026);
        if(stage==4){
            vec2 track=vec2(p.x-t,p.y);
            float line=abs(fract(track.y/2.1)-.5);
            float marker=abs(fract((track.x-.42*track.y)/5.3)-.5);
            float rail=1.-smoothstep(.009,.015,line);
            float dash=(1.-smoothstep(.0,.032,marker))*step(.52,abs(track.y))*step(abs(track.y),1.34);
            floorCol+=vec3(.47)*rail+orange*dash*.65;
            floorCol+=orange*.19*exp(-sq(line*10.));
            if(tm>=28.&&tm<30.)floorCol+=orange*.84;
        }else{
            float r=length(p*vec2(.73,1.));
            float ring=r-4.*age;
            float wave=sin(39.*ring+1.8*sin(10.*p.x))*exp(-sq(ring*1.54));
            floorCol+=orange*glow*(.36+.34*wave)*exp(-.37*sq(ring))*1.41;
        }
        floorCol+=orange*glow*.42*exp(-.5*sq(p.x)-2.*sq(p.y));
        float ao=exp(-.79*p.x*p.x-3.1*p.y*p.y);
        float dark=ao*.72*exp(-pose.y*2.);
        dark+=.93*exp(-.72*pow(p.x,4.)-7.*p.y*p.y-10.*pose.y);
        floorCol*=max(.02,1.-dark);
        floorCol*=.69+.51*texture(rnd,vec2(p.x-t,p.y)*.37).r;
        col=mix(wall,floorCol,smoothstep(.008,.225,-ray.y));
    }
    if(wire>0)col=vec3(.015,.016,.018);
    frag=vec4(col,0.);
}
