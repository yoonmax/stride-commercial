#version 330
in vec3 light;
out vec4 frag;
void main(){
    float d=length(gl_PointCoord-.5);
    frag=vec4((1.-smoothstep(.06,.5,d))*light,0.);
}
