using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

/// 打包測試用的畫面：會轉的八角籠和方塊、版本字樣、每秒幀數、點一下換顏色。
/// 正式場景做好後整個檔案可以刪掉。
public class BuildTest : MonoBehaviour
{
    static readonly Color[] Colors =
    {
        new Color(0.85f, 0.12f, 0.12f), new Color(0.15f, 0.40f, 0.95f),
        new Color(0.95f, 0.75f, 0.10f), new Color(0.15f, 0.75f, 0.35f),
    };

    Transform cage, box;
    Material boxMaterial;
    int taps;
    float fps = 60f;
    GUIStyle style;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Boot() => new GameObject("BuildTest").AddComponent<BuildTest>();

    void Start()
    {
        Application.targetFrameRate = 60;

        Camera cam = Camera.main;
        cam.transform.position = new Vector3(0f, 4.2f, -7.5f);
        cam.transform.LookAt(new Vector3(0f, 0.6f, 0f));
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.05f, 0.06f, 0.09f);

        cage = new GameObject("Cage").transform;
        MakePrism("Floor", cage, 8, 3.6f, 0.2f, new Color(0.75f, 0.75f, 0.72f));
        for (int i = 0; i < 8; i++)
        {
            float a = (i + 0.5f) * Mathf.PI / 4f;
            Transform post = MakePrism("Post", cage, 8, 0.12f, 1.6f, new Color(0.12f, 0.12f, 0.14f)).transform;
            post.localPosition = new Vector3(Mathf.Cos(a) * 3.4f, 0.8f, Mathf.Sin(a) * 3.4f);
        }

        MeshRenderer r = MakePrism("Box", null, 4, 0.9f, 1.25f, Colors[0]);
        box = r.transform;
        boxMaterial = r.sharedMaterial;
    }

    void Update()
    {
        fps = Mathf.Lerp(fps, 1f / Mathf.Max(Time.unscaledDeltaTime, 0.0001f), 0.05f);
        cage.Rotate(0f, 12f * Time.deltaTime, 0f);
        box.Rotate(25f * Time.deltaTime, 60f * Time.deltaTime, 0f);
        box.position = new Vector3(0f, 1.4f + Mathf.Sin(Time.time * 2f) * 0.3f, 0f);

        if (Pointer.current != null && Pointer.current.press.wasPressedThisFrame)
        {
            taps++;
            boxMaterial.SetColor("_BaseColor", Colors[taps % Colors.Length]);
        }
    }

    void OnGUI()
    {
        style ??= new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold };
        style.fontSize = Screen.height / 20;
        style.normal.textColor = Color.white;

        Rect safe = Screen.safeArea;
        string text =
            $"Octagon Unity {Application.version}\n" +
            $"Unity {Application.unityVersion}\n" +
            $"{fps:0} FPS   Taps {taps}\n" +
            $"{SystemInfo.deviceModel} / {SystemInfo.graphicsDeviceType}";
        GUI.Label(new Rect(safe.x + 24f, Screen.height - safe.yMax + 24f, safe.width, safe.height), text, style);
    }

    /// 正 n 邊形柱體，中心在原點。自己做網格，不依賴會被打包精簡掉的內建圖元。
    static MeshRenderer MakePrism(string name, Transform parent, int sides, float radius, float height, Color color)
    {
        var verts = new List<Vector3>();
        var tris = new List<int>();
        Vector3 P(int i, float y)
        {
            float a = (i + 0.5f) * 2f * Mathf.PI / sides;
            return new Vector3(Mathf.Cos(a) * radius, y, Mathf.Sin(a) * radius);
        }
        void Tri(Vector3 a, Vector3 b, Vector3 c)
        {
            tris.Add(verts.Count); verts.Add(a);
            tris.Add(verts.Count); verts.Add(b);
            tris.Add(verts.Count); verts.Add(c);
        }

        float h = height / 2f;
        for (int i = 0; i < sides; i++)
        {
            Vector3 a0 = P(i, -h), b0 = P(i + 1, -h), a1 = P(i, h), b1 = P(i + 1, h);
            Tri(a0, a1, b1);
            Tri(a0, b1, b0);
            Tri(new Vector3(0f, h, 0f), b1, a1);
            Tri(new Vector3(0f, -h, 0f), a0, b0);
        }

        var mesh = new Mesh { name = name };
        mesh.SetVertices(verts);
        mesh.SetTriangles(tris, 0);
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();

        var go = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
        go.transform.SetParent(parent, false);
        go.GetComponent<MeshFilter>().sharedMesh = mesh;
        var renderer = go.GetComponent<MeshRenderer>();
        renderer.sharedMaterial = new Material(Resources.Load<Material>("BuildTestLit"));
        renderer.sharedMaterial.SetColor("_BaseColor", color);
        return renderer;
    }
}
