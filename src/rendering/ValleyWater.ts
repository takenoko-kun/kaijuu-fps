import {Scene, ShaderMaterial, Vector3} from "@babylonjs/core";

// One inexpensive shared surface; positions come from the gameplay creek spline.
// No framebuffer capture, render targets, per-object animation or external texture.
export class ValleyWaterMaterial extends ShaderMaterial {
  private readonly eye = new Vector3();
  private readonly sky = new Vector3();
  private readonly sun = new Vector3();

  constructor(scene: Scene) {
    super("grassland-creek", scene, {vertexSource:`
      precision highp float;
      attribute vec3 position;
      uniform mat4 world;
      uniform mat4 worldViewProjection;
      varying vec3 surface;
      void main() {
        surface = (world * vec4(position, 1.0)).xyz;
        gl_Position = worldViewProjection * vec4(position, 1.0);
      }
    `, fragmentSource:`
      precision highp float;
      varying vec3 surface;
      uniform vec3 viewEye, valleySky, valleySun;
      uniform float tick, daylight, haze;
      void main() {
        vec2 flow = surface.xz * vec2(.47,.71);
        float a = sin(dot(flow,vec2(1.0,.38))-tick*1.31);
        float b = sin(dot(flow,vec2(-.32,.94))-tick*1.89);
        float c = sin(dot(flow,vec2(2.24,.91))-tick*2.51);
        vec3 n = normalize(vec3(a*.126+c*.055,1.0,b*.128-c*.072));
        vec3 eyeDir = normalize(viewEye-surface);
        float facing = 1.0-clamp(abs(dot(n,eyeDir)),0.0,1.0);
        float reflectance = facing*facing*facing;
        float bright = pow(max(0.0,dot(reflect(-normalize(valleySun),n),eyeDir)),44.0);
        float currents = .50+.50*sin(flow.y*.37 + a*.57 + b*.84);
        vec3 water = mix(vec3(.075,.24,.27),vec3(.21,.42,.39),currents*.76);
        water *= .44+.56*daylight;
        water = mix(water,valleySky*.74,reflectance*.70);
        water += vec3(.90,.84,.66)*bright*daylight*.62;
        water += vec3(.11,.14,.13)*smoothstep(1.9,2.85,a+b+c)*daylight;
        float d = distance(viewEye,surface)*haze;
        gl_FragColor = vec4(mix(water,valleySky,1.0-exp(-d*d)),1.0);
      }
    `}, {
      attributes: ["position"],
      uniforms: ["world","worldViewProjection","viewEye","valleySky","valleySun","tick","daylight","haze"],
    });
    this.backFaceCulling = false;
  }

  frame(eye:number[],sky:number[],sun:number[],clock:number,day:number,fog:number) {
    this.setVector3("viewEye",this.eye.set(eye[0],eye[1],eye[2]));
    this.setVector3("valleySky",this.sky.set(sky[0],sky[1],sky[2]));
    this.setVector3("valleySun",this.sun.set(sun[0],sun[1],sun[2]));
    this.setFloat("tick",clock % 46000);
    this.setFloat("daylight",Math.max(.07,Math.min(1,day)));
    this.setFloat("haze",fog);
  }
}
