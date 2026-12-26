using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Octagon;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// 把 Assets/Private/Fighters 裡的模型檔組成可以直接用的選手（prefab），並拍照檢查。
/// 選單「Octagon」，或命令列 -executeMethod FighterImport.BuildAndShoot -shotPath 資料夾
public static class FighterImport
{
    const string Root = "Assets/Private/Fighters";
    static readonly string[] Names = { "Makhachev", "Topuria", "Holloway", "Poirier", "Pereira" };

    [MenuItem("Octagon/組裝選手")]
    public static void Build()
    {
        if (!Directory.Exists(Root)) throw new InvalidOperationException("找不到 " + Root + "，先把選手模型檔放進去");
        AssetDatabase.Refresh();
        Directory.CreateDirectory(Root + "/Materials");
        AssetDatabase.Refresh();
        foreach (string name in Names.Where(n => File.Exists($"{Root}/{n}.glb"))) Build(name);
        AssetDatabase.SaveAssets();
    }

    static void Build(string name)
    {
        var model = AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/{name}.glb");
        if (model == null) throw new InvalidOperationException(name + ".glb 沒有匯入成功，確認 glTFast 套件有裝好");
        var materials = Materials(name);
        var go = UnityEngine.Object.Instantiate(model);
        try
        {
            go.name = name;
            foreach (var r in go.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var list = r.sharedMaterials.Select(m => Match(materials, m, name, r.name)).ToList();
                if (r.name == "HeadSkin") list.Add(materials["HeadBack"]);   // 多出來的材質會再畫一次最後一段，也就是脖子淡出區
                r.sharedMaterials = list.ToArray();
                r.updateWhenOffscreen = true;    // 踢腿、倒地會離開原本的範圍
                if (r.name == "Cards" || r.name == "HairShell") r.shadowCastingMode = ShadowCastingMode.Off;
            }
            var rig = go.AddComponent<FighterRig>();
            var field = new SerializedObject(rig);
            field.FindProperty("rig").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>($"{Root}/{name}_rig.json");
            field.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(go, $"{Root}/{name}.prefab");
            Debug.Log("[FighterImport] " + name + " 組好了");
        }
        finally { UnityEngine.Object.DestroyImmediate(go); }
    }

    static Material Match(Dictionary<string, Material> all, Material old, string fighter, string part)
    {
        string key = old != null ? old.name.Replace(" (Instance)", "") : "";
        return all.TryGetValue(key, out var m) ? m : throw new InvalidOperationException($"{fighter} 的 {part} 用了不認得的材質「{key}」");
    }

    // 數字照寫實試看頁的 hd.js
    static Dictionary<string, Material> Materials(string name)
    {
        Texture2D Own(string t) => Load($"{name}_{t}");
        var skin = Load("d_skin");
        var cloth = Load("d_cloth");
        var all = new Dictionary<string, Material>();

        Material Part(string key, string part, Texture2D map, Texture2D normal, Texture2D mask, Texture2D detail, float tiling, float strength, float min, float max, Vector4 wrap)
        {
            var m = Create(name, key, "Octagon/Fighter");
            m.SetTexture("_BaseMap", map);
            m.SetTexture("_NormalMap", normal);
            m.SetTexture("_MaskMap", mask);
            m.SetTexture("_DetailMap", detail);
            m.SetFloat("_DetailTiling", tiling);
            m.SetFloat("_DetailStrength", strength);
            m.SetFloat("_RoughMin", min);
            m.SetFloat("_RoughMax", max);
            m.SetVector("_Wrap", wrap);
            Keyword(m, "_Part", part, "Plain", "Body", "Head", "Eye");
            if (normal != null) { m.SetFloat("_UseNormal", 1); m.EnableKeyword("_NORMALS"); }
            m.renderQueue = (int)RenderQueue.Geometry;
            return all[key] = m;
        }

        var body = Part("Body", "Body", Own("Body"), Own("BodyN"), Own("BodyM"), skin, 22, 0.22f, 0.42f, 0.66f, new Vector4(0.24f, 0.085f, 0.05f, 0));
        Blend(body, true);
        body.renderQueue += 1;      // 先畫頭，再畫身體（脖子上緣是淡出的）
        foreach (string key in new[] { "Head", "HeadBack", "HeadFade" })
        {
            var m = Part(key, "Head", Own("Head"), Own("HeadN"), Own("Hair"), skin, 9, 0.14f, 0.38f, 0.58f, new Vector4(0.27f, 0.15f, 0.11f, 0));
            if (key == "HeadBack") m.SetFloat("_Back", 1);
            if (key != "HeadFade") continue;
            Blend(m, false);
            m.renderQueue += 2;
            foreach (string pass in new[] { "ShadowCaster", "DepthOnly", "DepthNormalsOnly" }) m.SetShaderPassEnabled(pass, false);
        }
        Part("Eye", "Eye", Own("Eye"), null, null, skin, 1, 0, 0.10f, 0.14f, Vector4.zero);
        Part("Shorts", "Plain", Own("Shorts"), null, null, cloth, 9, 0.22f, 0.62f, 0.80f, Vector4.zero);
        Part("GloveL", "Plain", Own("GloveL"), null, null, skin, 8, 0.32f, 0.38f, 0.55f, Vector4.zero);
        Part("GloveR", "Plain", Own("GloveR"), null, null, skin, 8, 0.32f, 0.38f, 0.55f, Vector4.zero);
        Part("Piping", "Plain", null, null, null, skin, 1, 0, 0.5f, 0.6f, Vector4.zero).SetColor("_BaseColor", new Color(0.02f, 0.05f, 0.25f).gamma);

        Material Hair(string key, string kind, Texture2D map, float rough, float cutoff, int order)
        {
            var m = Create(name, key, "Octagon/FighterHair");
            m.SetTexture("_BaseMap", map);
            m.SetFloat("_Roughness", rough);
            m.SetFloat("_Cutoff", cutoff);
            Keyword(m, "_Kind", kind, "Card", "Shell", "Unlit");
            bool cut = cutoff > 0;
            m.SetFloat("_Cut", cut ? 1 : 0);
            if (cut) m.EnableKeyword("_CUT");
            m.SetFloat("_Coverage", cut ? 1 : 0);
            Set(m, cut ? BlendMode.One : BlendMode.SrcAlpha, cut ? BlendMode.Zero : BlendMode.OneMinusSrcAlpha, cut);
            m.renderQueue = (int)RenderQueue.AlphaTest + order;
            return all[key] = m;
        }

        var shell = Hair("HairShell", "Shell", Own("Head"), 0.85f, 0.06f, 0);
        shell.SetTexture("_HairMap", Own("Hair"));
        shell.SetTexture("_StrandMap", Load("d_hair"));
        shell.SetFloat("_Bias", 0);
        shell.SetFloat("_Cull", (float)CullMode.Back);   // 畫到背面的話，下巴邊緣會多一圈毛
        Hair("Cards_hair", "Card", Own("Cards"), 0.8f, 0.32f, 1);
        Hair("Cards_shade", "Unlit", null, 0.8f, 0, 2);
        Hair("Cards_wet", "Card", null, 0.3f, 0, 3);
        Hair("Cards_brow", "Card", Own("Cards"), 0.8f, 0, 4);
        Hair("Cards_lash", "Card", Own("Cards"), 0.8f, 0, 5);
        return all;
    }

    static Material Create(string fighter, string key, string shaderName)
    {
        var shader = Shader.Find(shaderName) ?? throw new InvalidOperationException("找不到 shader " + shaderName);
        string path = $"{Root}/Materials/{fighter}_{key}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) AssetDatabase.CreateAsset(m = new Material(shader), path);
        m.shader = shader;
        m.shaderKeywords = Array.Empty<string>();
        EditorUtility.SetDirty(m);
        return m;
    }

    static void Keyword(Material m, string property, string value, params string[] options)
    {
        m.SetFloat(property, Array.IndexOf(options, value));
        m.EnableKeyword(property.ToUpperInvariant() + "_" + value.ToUpperInvariant());
    }

    static void Blend(Material m, bool depth) => Set(m, BlendMode.SrcAlpha, BlendMode.OneMinusSrcAlpha, depth);

    static void Set(Material m, BlendMode src, BlendMode dst, bool depth)
    {
        m.SetFloat("_SrcBlend", (float)src);
        m.SetFloat("_DstBlend", (float)dst);
        m.SetFloat("_ZWrite", depth ? 1 : 0);
    }

    static Texture2D Load(string file) =>
        AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/{file}.png") ?? throw new InvalidOperationException("缺貼圖 " + file + ".png");

    /// 貼圖匯入設定：法線和遮罩不能當顏色處理；iPhone 用 ASTC，最大 2K
    sealed class Textures : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Root + "/Textures/")) return;
            string file = Path.GetFileNameWithoutExtension(assetPath);
            bool color = !file.StartsWith("d_") && !new[] { "BodyN", "HeadN", "BodyM", "Hair" }.Any(t => file.EndsWith("_" + t));
            var t = (TextureImporter)assetImporter;
            t.textureType = TextureImporterType.Default;    // 法線也用 Default：shader 直接讀 RGB
            t.sRGBTexture = color;
            t.mipmapEnabled = true;
            t.anisoLevel = 4;
            t.maxTextureSize = 4096;
            t.alphaIsTransparency = file.EndsWith("_Cards");
            t.wrapMode = file.StartsWith("d_") ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            t.filterMode = file == "d_hair" ? FilterMode.Point : FilterMode.Trilinear;
            t.SetPlatformTextureSettings(new TextureImporterPlatformSettings
            {
                name = "iPhone", overridden = true, maxTextureSize = 2048,
                format = color || file.EndsWith("BodyM") ? TextureImporterFormat.ASTC_6x6 : TextureImporterFormat.ASTC_4x4,
            });
        }
    }

    // ── 拍照檢查 ──
    static readonly (string clip, float at)[] Poses = { ("block_attack", 0f), ("high_attack", 0.4f), ("back_attack", 0.4f), ("gnp_attack", 0.4f) };

    [MenuItem("Octagon/組裝選手並拍照")]
    public static void BuildAndShoot()
    {
        Build();
        string[] args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-shotPath");
        string folder = i >= 0 && i + 1 < args.Length ? args[i + 1] : "Logs/Shots";
        Directory.CreateDirectory(folder);
        UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene);
        Lights();
        var camera = new GameObject("Camera").AddComponent<Camera>();
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(0.10f, 0.12f, 0.16f);
        camera.nearClipPlane = 0.05f;
        camera.allowHDR = true;
        camera.GetUniversalAdditionalCameraData().renderPostProcessing = true;
        // 亮部跟試看頁一樣用 ACES 壓，不然皮膚的油光會死白。正式場景也要開
        var volume = new GameObject("Volume").AddComponent<Volume>();
        volume.isGlobal = true;
        volume.priority = 100;
        volume.profile = ScriptableObject.CreateInstance<VolumeProfile>();
        volume.profile.Add<Tonemapping>(true).mode.value = TonemappingMode.ACES;

        foreach (string name in Names.Where(n => File.Exists($"{Root}/{n}.prefab")))
        {
            var clips = AssetDatabase.LoadAllAssetsAtPath($"{Root}/{name}_anim.glb").OfType<AnimationClip>().ToDictionary(c => c.name);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/{name}.prefab"));
            var rig = go.GetComponent<FighterRig>();
            rig.Load(AssetDatabase.LoadAssetAtPath<TextAsset>($"{Root}/{name}_rig.json"));
            var bones = go.GetComponentsInChildren<Transform>();
            Transform Bone(string b) => bones.First(t => t.name == b);
            foreach (var (clip, at) in Poses)
            {
                if (!clips.TryGetValue(clip, out var c)) throw new InvalidOperationException($"{name} 沒有動作 {clip}，有的是：{string.Join("、", clips.Keys)}");
                c.SampleAnimation(go, c.length * at);
                rig.Apply();
                Shoot(camera, Bone("Spine1").position, 2.3f, $"{folder}/{name}_{clip}.png");
                if (at == 0) Shoot(camera, Bone("Head").position + Vector3.up * 0.08f, 0.42f, $"{folder}/{name}_face.png", Bone("Head"));
            }
            UnityEngine.Object.DestroyImmediate(go);
        }
        Debug.Log("[FighterImport] 照片在 " + Path.GetFullPath(folder));
    }

    // 跟試看頁「寫實」同一組燈（X 軸反過來）
    static void Lights()
    {
        void Sun(string color, float power, Vector3 from, bool shadow)
        {
            var l = new GameObject("Light").AddComponent<Light>();
            l.type = LightType.Directional;
            l.color = ColorUtility.TryParseHtmlString(color, out var c) ? c : Color.white;
            l.intensity = power / Mathf.PI;         // three.js 的亮度沒有除以 π
            l.transform.rotation = Quaternion.LookRotation(-from);
            l.shadows = shadow ? LightShadows.Soft : LightShadows.None;
        }
        Sun("#fff8f0", 3.2f, new Vector3(-2.1f, 5.2f, 2.3f), true);
        Sun("#8fb2ff", 2.8f, new Vector3(3.6f, 2.6f, -3.4f), false);
        Sun("#ffd0a0", 1.5f, new Vector3(-3.8f, 2.4f, -3f), false);
        Sun("#fff4ec", 0.45f, new Vector3(0, 1.9f, 4f), false);
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color(0.50f, 0.51f, 0.55f);
        RenderSettings.ambientEquatorColor = new Color(0.42f, 0.41f, 0.42f);
        RenderSettings.ambientGroundColor = new Color(0.38f, 0.34f, 0.31f);
    }

    static void Shoot(Camera camera, Vector3 target, float height, string path, Transform face = null)
    {
        camera.fieldOfView = 25;
        float distance = height / 2 / Mathf.Tan(camera.fieldOfView / 2 * Mathf.Deg2Rad);
        // 臉從正面拍，其他從側前方拍；glTFast 匯入後模型面向 +Z
        Vector3 side = face != null ? face.forward : new Vector3(0.6f, 0.15f, 1f);
        camera.transform.position = target + side.normalized * distance;
        camera.transform.LookAt(target);
        var rt = new RenderTexture(1200, 1200, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
        camera.targetTexture = rt;
        camera.Render();
        RenderTexture.active = rt;
        var image = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
        image.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
        File.WriteAllBytes(path, image.EncodeToPNG());
        camera.targetTexture = null;
        RenderTexture.active = null;
        UnityEngine.Object.DestroyImmediate(image);
        UnityEngine.Object.DestroyImmediate(rt);
    }
}
