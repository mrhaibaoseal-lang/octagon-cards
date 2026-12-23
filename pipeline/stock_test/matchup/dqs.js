/* 保體積蒙皮（雙四元數）：短褲用。一般蒙皮在髖部轉超過 90 度時會把布擰成一條細繩（高踢最明顯），這個不會。
   每根骨頭先換回物件座標（把整個人的縮放消掉），再轉成雙四元數混合；壓縮過的模型骨頭矩陣帶有統一倍率 dS；正負號一律跟骨盆比，左右大腿差很多時才不會撕開 */
const DQV = h => ['#include <skinbase_vertex>', `
vec4 dR=vec4(0.,0.,0.,1.),dD=vec4(0.);float dS=1.;
{ mat4 I_=bindMatrixInverse,h_=I_*getBoneMatrix(${h}.)*bindMatrix;dS=length(h_[0].xyz);vec4 r0=mq_(mat3(h_)/dS),a=vec4(0.),b=vec4(0.);
 for(int i=0;i<4;i++){float w=skinWeight[i];if(w<=0.)continue;mat4 m=I_*getBoneMatrix(skinIndex[i])*bindMatrix;vec4 q=mq_(mat3(m)/dS);if(dot(q,r0)<0.)q=-q;vec3 t=m[3].xyz;a+=w*q;b+=w*.5*vec4(t*q.w+cross(t,q.xyz),-dot(t,q.xyz));}
 float l=length(a);dR=a/l;dD=b/l; }`];
const DQF = `
vec4 mq_(mat3 m){float t=m[0][0]+m[1][1]+m[2][2];vec4 q;
 if(t>0.){float s=sqrt(t+1.)*2.;q=vec4((m[1][2]-m[2][1])/s,(m[2][0]-m[0][2])/s,(m[0][1]-m[1][0])/s,.25*s);}
 else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){float s=sqrt(1.+m[0][0]-m[1][1]-m[2][2])*2.;q=vec4(.25*s,(m[1][0]+m[0][1])/s,(m[2][0]+m[0][2])/s,(m[1][2]-m[2][1])/s);}
 else if(m[1][1]>m[2][2]){float s=sqrt(1.+m[1][1]-m[0][0]-m[2][2])*2.;q=vec4((m[1][0]+m[0][1])/s,.25*s,(m[2][1]+m[1][2])/s,(m[2][0]-m[0][2])/s);}
 else{float s=sqrt(1.+m[2][2]-m[0][0]-m[1][1])*2.;q=vec4((m[2][0]+m[0][2])/s,(m[2][1]+m[1][2])/s,.25*s,(m[0][1]-m[1][0])/s);}return normalize(q);}
vec3 qr_(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
`;
const dqs = (m, hip) => { const f = m.onBeforeCompile, k = m.customProgramCacheKey(); m.onBeforeCompile = q => { f.call(m, q); const v = q.vertexShader; q.vertexShader = v.replace('#include <skinning_pars_vertex>', '#include <skinning_pars_vertex>' + DQF).replace(...DQV(hip)).replace('#include <skinnormal_vertex>', 'objectNormal=qr_(dR,objectNormal);').replace('#include <skinning_vertex>', 'transformed=qr_(dR,transformed*dS)+2.*(dR.w*dD.xyz-dD.w*dR.xyz+cross(dR.xyz,dD.xyz));'); if (q.vertexShader.split('dR').length < 8) console.log('保體積蒙皮沒有套上'); }; m.customProgramCacheKey = () => k + 'Q' + hip; return m; };
/* 寬褲內層（貼圖縮在角落那一小塊，畫成暗色）：從外面看到它就是折疊處翻出來了，不畫；從褲管往裡看照樣有 */
const lining = m => { const f = m.onBeforeCompile, k = m.customProgramCacheKey(); m.onBeforeCompile = q => { f.call(m, q); q.fragmentShader = q.fragmentShader.replace('#include <map_fragment>', 'if(!gl_FrontFacing&&vMapUv.x>.974&&vMapUv.x<.986&&vMapUv.y<.0255)discard;\n#include <map_fragment>'); }; m.customProgramCacheKey = () => k + 'I'; return m; };
