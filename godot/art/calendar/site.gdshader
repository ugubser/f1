shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform bool night;
uniform bool street;
varying vec3 p;
void vertex(){ p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){
	vec4 texel=texture(atlas,UV);
	ALPHA=texel.a;
	ALPHA_SCISSOR_THRESHOLD=.4;
	vec3 paint=texel.rgb*COLOR.rgb;
	ALBEDO=paint;
	ROUGHNESS=.77;
	SPECULAR=.18;
	float coarse=sin(p.x*3.+p.z)*sin(p.z*2.41-p.x);
	ALBEDO*=1.+.043*coarse;
	if(night){
		float lit=smoothstep(.53,1.,max(paint.r,max(paint.g,paint.b)));
		EMISSION=paint*(street ? .85 : (.13+lit*.45));
	}
}
