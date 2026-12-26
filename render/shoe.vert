#version 330
uniform mat4 vp;
uniform vec4 pose;
uniform float sep[7];
uniform float tm;
in vec3 pos,normal,base;
in vec4 info;
in vec2 uv,ao;
out vec3 P,N,C,Q;
out vec2 st;
out float visibility;
flat out int kind;
out vec2 spec;
void main(){
    int l=int(info.x);
    kind=int(info.y);
    vec3 p=pos;
    float pressure=pose.z*(.67+.33*smoothstep(-.8,.85,p.x));
    float foam=smoothstep(.03,.4,p.y);
    p.y-=.151*foam*pressure;
    p.z*=1.+.117*pressure*sin(foam*3.141593);
    if(kind==LACE){
        float freeEnd=smoothstep(.018,.083,abs(p.z))*(1.-smoothstep(.085,.18,abs(p.z)));
        p.y+=pose.w*freeEnd*(.031+.019*sin(11.*tm+p.x*12.));
    }
    float shift=sep[l];
    if(kind==STONE && l==4)shift=mix(sep[5],sep[6],.52);
    p.y+=shift;
    float c=cos(pose.x),s=sin(pose.x);
    mat3 rot=mat3(c,s,0,-s,c,0,0,0,1);
    P=rot*p+vec3(0,pose.y,0);
    N=rot*normal;
    C=base;Q=pos;st=uv;
    spec=info.zw;
    visibility=mix(ao.x,ao.y,smoothstep(0.,.44,sep[0]));
    gl_Position=vp*vec4(P,1);
}
