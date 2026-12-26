#version 330
uniform sampler2D hdr;
uniform float focus,aperture,tm,mixWeight;
uniform int stage,poster;
in vec2 uv;
out vec4 frag;
vec3 curve(vec3 x){
    // Parametric shoulder with room for saturated orange.
    x=max(vec3(.0),x-.003);
    return pow((x*(1.93*x+.19))/(x*(1.75*x+.71)+.106),vec3(.455));
}
void main(){
    vec4 raw=texture(hdr,uv);
    vec3 color=raw.rgb;
    float blur=clamp(aperture*abs(1./max(.0001,raw.a)-focus)*3.9,0.,aperture);
    if(blur>.22){
        vec2 delta=blur/vec2(1920,1080);
        vec2 dir=vec2(1.,0.);
        for(int i=1;i<=28;i++){
            dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
            color+=texture(hdr,uv+dir*delta*sqrt(float(i)/28.)).rgb;
        }
        color/=29.;
    }
    float vignette=dot(uv-.5,uv-.5);
    vec3 outColor=curve(color*(stage==5?1.35:1.)*(1.-.54*vignette));
    if(stage==0){
        vec2 delta=uv-.5;
        float flash=exp(-abs(tm-.25)*6.7);
        float slit=abs(delta.y-.13*delta.x);
        float ray=atan(delta.y,delta.x);
        float streaks=pow(.5+.5*sin(137.*ray+11.*sin(23.*ray)),20.);
        outColor+=vec3(1.,.276,.082)*flash*(.42*exp(-49.*dot(delta,delta))+1.45*exp(-180.*slit)+.27*streaks);
        outColor*=smoothstep(0.,.21,tm);
    }
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))+.211*tm));
    outColor+=(grain-.5)*.014;
    if(poster==1){vec2 b=min(uv,1.-uv);outColor=mix(vec3(233.,232.,228.)/255.,outColor,smoothstep(.02,.104,min(b.x,b.y)));}
    frag=vec4(outColor,mixWeight);
}
