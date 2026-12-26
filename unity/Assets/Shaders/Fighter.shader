// 選手的身體、頭、眼睛、短褲、手套。數字照寫實試看頁的 hd.js（hMat），改一邊要改另一邊。
// 模型用 glTFast 匯入：它會把 UV 的 v 上下翻，所以 uv1.y 要翻回來；法線圖是 glTF 標準方向（綠色朝上）。
Shader "Octagon/Fighter"
{
    Properties
    {
        [MainTexture] _BaseMap("顏色", 2D) = "white" {}
        [MainColor] _BaseColor("顏色倍率", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _NormalMap("法線（不壓成 DXT5nm，直接讀 RGB）", 2D) = "gray" {}
        [Toggle(_NORMALS)] _UseNormal("有法線圖", Float) = 0
        [NoScaleOffset] _MaskMap("身體：R 粗糙度 G 凹陷 B 透光／頭：頭髮圖", 2D) = "gray" {}
        [NoScaleOffset] _DetailMap("細節：RG 法線 B 油光變化", 2D) = "gray" {}
        _DetailTiling("細節重複次數", Float) = 12
        _DetailStrength("細節強度", Float) = 0.2
        _RoughMin("粗糙度最低", Range(0, 1)) = 0.4
        _RoughMax("粗糙度最高", Range(0, 1)) = 0.6
        _Wrap("透光（紅綠藍）", Vector) = (0, 0, 0, 0)
        [KeywordEnum(Plain, Body, Head, Eye)] _Part("部位", Float) = 0
        [Toggle] _Back("脖子淡出區背後墊的那層", Float) = 0
        [HideInInspector] _SrcBlend("", Float) = 1
        [HideInInspector] _DstBlend("", Float) = 0
        [HideInInspector] _ZWrite("", Float) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        Cull Off

        HLSLINCLUDE
        #include "FighterLighting.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_NormalMap); SAMPLER(sampler_NormalMap);
        TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        TEXTURE2D(_DetailMap); SAMPLER(sampler_DetailMap);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _BaseColor, _Wrap;
            float _DetailTiling;
            half _DetailStrength, _RoughMin, _RoughMax, _UseNormal, _Part, _Back, _SrcBlend, _DstBlend, _ZWrite;
        CBUFFER_END

        struct Attributes
        {
            float4 positionOS : POSITION;
            float3 normalOS : NORMAL;
            float2 uv : TEXCOORD0;
            float2 uv1 : TEXCOORD1;     // 身體：x 不透明度，y 往前推多少（被 glTFast 翻過）
            half4 color : COLOR;        // 頭：a 是脖子的淡出
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct Varyings
        {
            float4 positionCS : SV_POSITION;
            float2 uv : TEXCOORD0;
            float3 positionWS : TEXCOORD1;
            half3 normalWS : TEXCOORD2;
            half2 fade : TEXCOORD3;     // x 淡出，y 霧
            UNITY_VERTEX_OUTPUT_STEREO
        };

        half FadeOf(Attributes v)
        {
        #if defined(_PART_BODY)
            return v.uv1.x;
        #elif defined(_PART_HEAD)
            return v.color.a;
        #else
            return 1;
        #endif
        }
        // 淡出以外被切掉的部分，影子和深度也要一起切
        void ClipFade(half fade)
        {
        #if defined(_PART_BODY)
            clip(fade - 0.02);
        #elif defined(_PART_HEAD)
            clip(fade - 0.08);
        #endif
        }
        Varyings Vert(Attributes v)
        {
            Varyings o = (Varyings)0;
            UNITY_SETUP_INSTANCE_ID(v);
            UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
            o.normalWS = TransformObjectToWorldNormal(v.normalOS);
            o.positionCS = TransformWorldToHClip(o.positionWS);
            o.uv = v.uv;
            o.fade.x = FadeOf(v);
        #if defined(_PART_BODY)
            o.positionCS = PushDepth(o.positionWS, o.positionCS, 0.008 * (1 - v.uv1.y));
        #elif defined(_PART_HEAD)
            o.positionCS = PushDepth(o.positionWS, o.positionCS,
                _Back > 0.5 ? -0.0004 - 0.0016 * smoothstep(1, 0.8, v.color.a) : 0.014 * step(v.color.a, 0.999));
        #endif
            o.fade.y = ComputeFogFactor(o.positionCS.z);
            return o;
        }
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForwardOnly" }
            Blend [_SrcBlend] [_DstBlend], One OneMinusSrcAlpha
            ZWrite [_ZWrite]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local _PART_PLAIN _PART_BODY _PART_HEAD _PART_EYE
            #pragma shader_feature_local_fragment _NORMALS
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            half4 Frag(Varyings i, bool front : SV_IsFrontFace) : SV_Target
            {
                float2 uv = i.uv;
                half4 base = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv) * _BaseColor;
                half sweat = SAMPLE_TEXTURE2D(_DetailMap, sampler_DetailMap, uv * 2.3).b * 0.6
                           + SAMPLE_TEXTURE2D(_DetailMap, sampler_DetailMap, uv * 7.1).b * 0.4;
                Surface s;
                s.albedo = base.rgb;
                s.alpha = 1;
                s.wrap = _Wrap.rgb;
                s.roughness = lerp(_RoughMin, _RoughMax, smoothstep(0.25, 0.75, sweat));

            #if defined(_PART_BODY)
                ClipFade(i.fade.x);
                half3 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv).rgb;
                s.roughness = clamp(mask.r - 0.07 + (sweat - 0.5) * 0.34, 0.2, 0.9);
                s.albedo *= lerp(half3(0.80, 0.66, 0.60), half3(1, 1, 1), mask.g);
                s.wrap *= 0.55 + mask.b;
                s.alpha = i.fade.x;
            #elif defined(_PART_HEAD)
                half hair = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv).g;
                half dark = 1 - smoothstep(0.02, 0.07, dot(s.albedo, half3(0.33, 0.33, 0.33)));
                s.roughness = lerp(s.roughness, 0.78, max(hair, dark));
                s.alpha = max(smoothstep(0.05, 0.75, i.fade.x),
                              smoothstep(0.25, 0.6, hair) * smoothstep(0.03, 0.35, i.fade.x));
                if (_Back > 0.5) { clip(s.alpha - 0.3); s.alpha = 1; }   // 墊一層不透明的，轉頭時不會透出背景
            #endif

                // 用畫面上的變化量算切線：形狀修正後切線也會跟著對
                half3 vertexNormal = normalize(i.normalWS);
                float3 px = ddx(i.positionWS), py = ddy(i.positionWS);
                float2 ux = ddx(uv), uy = ddy(uv);
                float3 rx = cross(py, vertexNormal), ry = cross(vertexNormal, px);
                float3 t = rx * ux.x + ry * uy.x, b = rx * ux.y + ry * uy.y;
                float len = max(dot(t, t), dot(b, b));
                float k = len > 0 ? rsqrt(len) * (dot(px, rx) < 0 ? -1 : 1) : 0;
                t *= k; b *= k;

                half2 fine = (SAMPLE_TEXTURE2D(_DetailMap, sampler_DetailMap, uv * _DetailTiling).rg * 2 - 1) * _DetailStrength;
                half3 n = vertexNormal;
            #if defined(_NORMALS)
                half3 bump = SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, uv).rgb * 2 - 1;
                n = normalize(t * bump.x + b * bump.y + n * bump.z);
            #endif
                n = normalize(n + t * fine.x - b * fine.y);
            #if defined(_PART_PLAIN)
                n = front ? n : -n;
            #endif

                half4 color = LightFighter(s, i.positionWS, n, i.positionCS, i.fade.y);
            #if defined(_PART_BODY)
                if (!front && uv.y < 0.8) color.rgb *= half3(0.78, 0.68, 0.63);
            #elif defined(_PART_EYE)
                color.rgb *= lerp(1, 0.38, smoothstep(0.02, 0.30, vertexNormal.y));   // 上眼皮的影子
            #endif
                return color;
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0

            HLSLPROGRAM
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #pragma shader_feature_local _PART_PLAIN _PART_BODY _PART_HEAD _PART_EYE
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;

            Varyings ShadowVert(Attributes v)
            {
                Varyings o = Vert(v);
            #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                float3 dir = normalize(_LightPosition - o.positionWS);
            #else
                float3 dir = _LightDirection;
            #endif
                float3 p = o.positionWS;
            #if defined(_PART_HEAD)
                p -= dir * 0.016 * smoothstep(1, 0.9, v.color.a);   // 脖子淡出區的影子往後推，不會在身體上印出鋸齒
            #endif
                o.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(p, o.normalWS, dir)));
                return o;
            }
            half4 ShadowFrag(Varyings i) : SV_Target { ClipFade(i.fade.x); return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment DepthFrag
            #pragma shader_feature_local _PART_PLAIN _PART_BODY _PART_HEAD _PART_EYE
            half DepthFrag(Varyings i) : SV_Target { ClipFade(i.fade.x); return i.positionCS.z; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormalsOnly" }

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment NormalFrag
            #pragma shader_feature_local _PART_PLAIN _PART_BODY _PART_HEAD _PART_EYE
            half4 NormalFrag(Varyings i) : SV_Target { ClipFade(i.fade.x); return half4(NormalizeNormalPerPixel(i.normalWS), 0); }
            ENDHLSL
        }
    }
}
