#version 330
uniform mat4 vp;
uniform float age,scale;
uniform int stage;
in vec4 seed;
out vec3 light;
void main(){
    float t=max(0.,age-seed.y*.041);
    float a=seed.x*6.283185;
    float speed=.59+5.1*seed.w;
    float r=speed*(1.-exp(-t*2.7))*.54;
    float jump=(.33+seed.z*seed.z*3.2)*t-4.1*t*t;
    vec3 p=vec3((seed.y-.5)*2.11+cos(a)*r,max(0.,jump)+.006,sin(a)*(.32+r));
    if(stage==4)p.x+=4.*t;
    if(stage==0){
        p=vec3(cos(a)*r*1.52,.62+sin(a)*r*.69,(seed.z-.5)*2.4);
    }
    gl_Position=vp*vec4(p,1);
    float size=scale*(.8+pow(seed.w,4.)*4.4);
    gl_PointSize=clamp(size*6./gl_Position.w,1.,19.);
    float fade=step(.0001,t)*(1.-smoothstep(.0,.25+.65*seed.w,t));
    light=fade*(seed.z>.79?vec3(3.,.44,.034):vec3(.43,.39,.33))*min(1.,size);
}
