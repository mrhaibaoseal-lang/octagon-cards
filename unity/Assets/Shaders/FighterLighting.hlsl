#ifndef OCTAGON_FIGHTER_LIGHTING
#define OCTAGON_FIGHTER_LIGHTING
// 選手共用的打光。跟內建 Lit 的差別：明暗交界會透紅（wrap），其他照 URP 的做法。
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

struct Surface
{
    half3 albedo;
    half roughness;
    half3 wrap;      // 光透進皮膚的程度（紅、綠、藍），0 就是一般材質
    half alpha;
};

half3 LightOne(Light light, BRDFData brdf, half3 normal, half3 view, half3 wrap)
{
    half nl = dot(normal, light.direction);
    half3 soft = saturate((nl + wrap) / ((1 + wrap) * (1 + wrap)));
    half3 diffuse = brdf.diffuse * soft;
    half3 specular = brdf.specular * DirectBRDFSpecular(brdf, normal, light.direction, view) * saturate(nl);
    return (diffuse + specular) * light.color * (light.distanceAttenuation * light.shadowAttenuation);
}

half4 LightFighter(Surface s, float3 positionWS, half3 normal, float4 positionCS, half fog)
{
    half3 view = GetWorldSpaceNormalizeViewDir(positionWS);
    half alpha = 1;
    BRDFData brdf;
    InitializeBRDFData(s.albedo, 0, half3(0, 0, 0), 1 - s.roughness, alpha, brdf);

    InputData inputData = (InputData)0;   // 分區光源的迴圈會用到這個名字
    inputData.positionWS = positionWS;
    inputData.normalWS = normal;
    inputData.viewDirectionWS = view;
    inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(positionCS);

    AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, 1);
    half3 color = GlobalIllumination(brdf, SampleSH(normal), ao.indirectAmbientOcclusion, positionWS, normal, view);

    Light main = GetMainLight(TransformWorldToShadowCoord(positionWS), positionWS, half4(1, 1, 1, 1));
    main.color *= ao.directAmbientOcclusion;
    color += LightOne(main, brdf, normal, view, s.wrap);

#if defined(_ADDITIONAL_LIGHTS)
    uint pixelLightCount = GetAdditionalLightsCount();
    #if USE_CLUSTER_LIGHT_LOOP
    for (uint i = 0; i < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); i++)
        color += LightOne(GetAdditionalLight(i, positionWS, half4(1, 1, 1, 1)), brdf, normal, view, s.wrap);
    #endif
    LIGHT_LOOP_BEGIN(pixelLightCount)
        color += LightOne(GetAdditionalLight(lightIndex, positionWS, half4(1, 1, 1, 1)), brdf, normal, view, s.wrap);
    LIGHT_LOOP_END
#endif
    return half4(MixFog(color, fog), s.alpha);
}

// 往鏡頭方向推近一點點的深度（公尺），畫面位置不變：兩層皮膚疊在一起時決定誰在上面
float4 PushDepth(float3 positionWS, float4 positionCS, float meters)
{
    float3 near = positionWS + GetWorldSpaceNormalizeViewDir(positionWS) * meters;
    float4 cs = TransformWorldToHClip(near);
    positionCS.z = cs.z / cs.w * positionCS.w;
    return positionCS;
}
#endif
