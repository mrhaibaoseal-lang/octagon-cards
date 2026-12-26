using System;
using System.Collections.Generic;
using UnityEngine;
using NQuaternion = System.Numerics.Quaternion;
using NVector3 = System.Numerics.Vector3;

namespace Octagon
{
    /// <summary>
    /// 掛在選手模型的最上層。動作擺好骨頭之後，每格帶動肩膀輔助骨和修正形狀，
    /// 手抬高、手肘彎曲、踢腿時身體才不會凹扁。模型用 glTFast 匯入，rig 填同名的 _rig.json。
    /// </summary>
    public sealed class FighterRig : MonoBehaviour
    {
        [SerializeField] TextAsset rig;

        [Serializable] class RigFile { public float clamp; public BoneFile[] bones; public HelperFile[] helpers; public BendFile[] bends; public SetFile[] sets; }
        [Serializable] class BoneFile { public string name; public float[] rotation, position; }
        [Serializable] class HelperFile { public string side; public float[] c, a, p; }
        [Serializable] class BendFile { public string up, mid; public float[] axis, dir, ang; public string[] shapes; }
        [Serializable] class SetFile { public string mesh, feature; public float sigma; public int dim; public float[] centers, weights; public string[] shapes; }

        sealed class BoundSet
        {
            public FighterRigCore.ShapeSet Shapes;
            public SkinnedMeshRenderer Renderer;
            public int[] Index;
            public float[] Value;
        }

        FighterRigCore core;
        readonly List<(string name, Transform bone)> inputs = new List<(string, Transform)>();
        readonly List<(FighterRigCore.Helper data, Transform[] bones)> helpers = new List<(FighterRigCore.Helper, Transform[])>();
        readonly List<(FighterRigCore.Bend data, int first, int second)> bends = new List<(FighterRigCore.Bend, int, int)>();
        readonly List<BoundSet> sets = new List<BoundSet>();
        readonly NVector3[] positions = new NVector3[3];
        readonly NQuaternion[] rotations = new NQuaternion[3];
        SkinnedMeshRenderer body;

        public void Load(TextAsset file)
        {
            rig = file;
            Build();
        }

        void Awake()
        {
            if (rig != null) Build();
        }

        void Build()
        {
            var file = JsonUtility.FromJson<RigFile>(rig.text);
            var all = new Dictionary<string, Transform>();
            foreach (var t in GetComponentsInChildren<Transform>(true)) all[t.name] = t;

            inputs.Clear(); helpers.Clear(); bends.Clear(); sets.Clear();
            var binds = new Dictionary<string, FighterRigCore.Bind>();
            foreach (var b in file.bones)
            {
                binds[b.name] = new FighterRigCore.Bind { Rotation = new NQuaternion(b.rotation[0], b.rotation[1], b.rotation[2], b.rotation[3]), Position = Vector(b.position) };
                inputs.Add((b.name, Find(all, b.name)));
            }
            core = new FighterRigCore(binds, file.clamp);

            foreach (var h in file.helpers)
            {
                var bones = new Transform[3];
                for (var i = 0; i < 3; i++) bones[i] = Find(all, h.side + "ShoulderHelper" + i);
                helpers.Add((new FighterRigCore.Helper { Side = h.side, Joint = Vector(h.c), Arm = Vector(h.a), Blade = Vector(h.p) }, bones));
            }

            body = Find(all, "Body").GetComponent<SkinnedMeshRenderer>();
            foreach (var b in file.bends)
                bends.Add((new FighterRigCore.Bend { Up = b.up, Mid = b.mid, Axis = Vector(b.axis), Direction = Vector(b.dir), Angle0 = b.ang[0], Angle1 = b.ang[1] }, Shape(body, b.shapes[0]), Shape(body, b.shapes[1])));

            foreach (var s in file.sets)
            {
                var renderer = Find(all, s.mesh).GetComponent<SkinnedMeshRenderer>();
                var set = new BoundSet
                {
                    Shapes = new FighterRigCore.ShapeSet { Feature = s.feature, Sigma = s.sigma, Dim = s.dim, Centers = s.centers, Weights = s.weights, Count = s.shapes.Length },
                    Renderer = renderer,
                    Index = new int[s.shapes.Length],
                    Value = new float[s.shapes.Length],
                };
                for (var i = 0; i < s.shapes.Length; i++) set.Index[i] = Shape(renderer, s.shapes[i]);
                sets.Add(set);
            }
        }

        // Animator 在 Update 之後擺骨頭，所以在 LateUpdate 才讀得到這一格的姿勢
        void LateUpdate() => Apply();

        /// <summary>照目前的骨頭姿勢算一次修正；編輯器裡拍照檢查時直接呼叫。</summary>
        public void Apply()
        {
            if (core == null) return;
            foreach (var (name, bone) in inputs) core.SetLocal(name, ToGltf(bone.localRotation));

            foreach (var (data, bones) in helpers)
            {
                core.SolveHelper(data, positions, rotations);
                for (var i = 0; i < 3; i++) bones[i].SetLocalPositionAndRotation(ToUnity(positions[i]), ToUnity(rotations[i]));
            }

            foreach (var (data, first, second) in bends)
            {
                var (a, b) = core.SolveBend(data);
                body.SetBlendShapeWeight(first, a);
                body.SetBlendShapeWeight(second, b);
            }

            foreach (var set in sets)
            {
                core.SolveShapes(set.Shapes, set.Value);
                for (var i = 0; i < set.Index.Length; i++) set.Renderer.SetBlendShapeWeight(set.Index[i], set.Value[i]);
            }
        }

        static Transform Find(Dictionary<string, Transform> all, string name) =>
            all.TryGetValue(name, out var t) ? t : throw new InvalidOperationException("模型裡找不到 " + name);

        // glTFast 匯入的形狀滿格是 1，不是 100
        static int Shape(SkinnedMeshRenderer renderer, string name)
        {
            var index = renderer.sharedMesh.GetBlendShapeIndex(name);
            return index >= 0 ? index : throw new InvalidOperationException(renderer.name + " 找不到修正形狀 " + name);
        }

        static NVector3 Vector(float[] v) => new NVector3(v[0], v[1], v[2]);

        // glTFast 把 X 軸反過來，換成 Unity 的左手座標
        static NQuaternion ToGltf(Quaternion q) => new NQuaternion(q.x, -q.y, -q.z, q.w);
        static Quaternion ToUnity(NQuaternion q) => new Quaternion(q.X, -q.Y, -q.Z, q.W);
        static Vector3 ToUnity(NVector3 v) => new Vector3(-v.X, v.Y, v.Z);
    }
}
