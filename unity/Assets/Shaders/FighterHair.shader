// 短髮鬍子（一層層往外長的外殼）、睫毛、眉毛、髮片、眼皮陰影、眼睛濕潤線。數字照試看頁的 hd.js（shells、cards）。
Shader "Octagon/FighterHair"
{
    Properties
    {
        [MainTexture] _BaseMap("顏色", 2D) = "white" {}
        [NoScaleOffset] _HairMap("外殼：R 長度 G 密度", 2D) = "black" {}
        [NoScaleOffset] _StrandMap("外殼：R 長短 G 髮絲 B 編號（不要平滑）", 2D) = "gray" {}
        _Roughness("粗糙度", Range(0, 1)) = 0.8
        _Cutoff("透明切掉", Range(0, 1)) = 0.32
        [KeywordEnum(Card, Shell, Unlit)] _Kind("種類", Float) = 0
        [Toggle(_CUT)] _Cut("用切的，不用半透明", Float) = 0
        [HideInInspector] _SrcBlend("", Float) = 5
        [HideInInspector] _DstBlend("", Float) = 10
        [HideInInspector] _ZWrite("", Float) = 0
        [HideInInspector] _Coverage("", Float) = 0
        [HideInInspector] _Bias("", Float) = -4
        [HideInInspector] _Cull("", Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "TransparentCutout" "Queue" = "AlphaTest" }
        Cull [_Cull]

        HLSLINCLUDE
        #include "FighterLighting.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_HairMap); SAMPLER(sampler_HairMap);
        TEXTURE2D(_StrandMap); SAMPLER(sampler_StrandMap);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half _Roughness, _Cutoff, _Kind, _Cut, _SrcBlend, _DstBlend, _ZWrite, _Coverage, _Bias, _Cull;
        CBUFFER_END

        struct Attributes
        {
            float4 positionOS : POSITION;
            float3 normalOS : NORMAL;
            float2 uv : TEXCOORD0;
            half4 color : COLOR;      // 髮片：顏色；外殼：r 是第幾層（0～1）
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct Varyings
        {
            float4 positionCS : SV_POSITION;
            float2 uv : TEXCOORD0;
            float3 positionWS : TEXCOORD1;
            half4 normalFog : TEXCOORD2;
            half4 color : COLOR;
            UNITY_VERTEX_OUTPUT_STEREO
        };
        Varyings Vert(Attributes v)
        {
            Varyings o = (Varyings)0;
            UNITY_SETUP_INSTANCE_ID(v);
            UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
            o.positionCS = TransformWorldToHClip(o.positionWS);
            o.uv = v.uv;
            o.color = v.color;
            o.normalFog = half4(TransformObjectToWorldNormal(v.normalOS), ComputeFogFactor(o.positionCS.z));
            return o;
        }
        half4 HairColor(Varyings i)
        {
            half4 base = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
        #if defined(_KIND_SHELL)
            half h = i.color.r;
            float2 g = float2(i.uv.x, 1 - i.uv.y);      // 試看頁的 UV 方向
            float2 hu = g * 4 + float2(0.010 * sin(g.y * 50) + 0.006, -0.030) * h;
            half3 strand = SAMPLE_TEXTURE2D(_StrandMap, sampler_StrandMap, float2(hu.x, 1 - hu.y)).rgb;
            half2 hair = SAMPLE_TEXTURE2D(_HairMap, sampler_HairMap, i.uv).rg;
            half density = smoothstep(0.25, 0.95, hair.g) * smoothstep(0.04, 0.30, hair.r);
            half a = smoothstep(h * 0.95, h * 0.95 + 0.12, strand.r * (0.35 + 0.65 * density))
                   * smoothstep(0.26 + 0.2 * h, 0.42 + 0.2 * h, strand.g)
                   * smoothstep(strand.b * 0.8, strand.b * 0.8 + 0.2, density);
            return half4(base.rgb * (0.45 + 1.2 * strand.b) * (0.7 + 0.8 * h) + half3(0.006, 0.004, 0.003), a);
        #elif defined(_KIND_UNLIT)
            return i.color;
        #else
            return base * i.color;
        #endif
        }
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForwardOnly" }
            Blend [_SrcBlend] [_DstBlend], One OneMinusSrcAlpha
            ZWrite [_ZWrite]
            AlphaToMask [_Coverage]
            Offset -1, [_Bias]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _KIND_CARD _KIND_SHELL _KIND_UNLIT
            #pragma shader_feature_local_fragment _CUT
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            half4 Frag(Varyings i) : SV_Target
            {
                half4 c = HairColor(i);
            #if defined(_CUT)
            #if !defined(_KIND_SHELL)
                c.a = saturate((c.a - _Cutoff) / max(fwidth(c.a), 0.0001) + 0.5);   // 髮絲邊緣交給抗鋸齒，不會一格格
                clip(c.a - 0.05);
            #else
                clip(c.a - _Cutoff);
            #endif
            #endif
            #if defined(_KIND_UNLIT)
                return half4(MixFog(c.rgb, i.normalFog.w), c.a);
            #else
                Surface s;
                s.albedo = c.rgb; s.alpha = c.a; s.roughness = _Roughness; s.wrap = 0;
                return LightFighter(s, i.positionWS, normalize(i.normalFog.xyz), i.positionCS, i.normalFog.w);
            #endif
            }
            ENDHLSL
        }
    }
}
