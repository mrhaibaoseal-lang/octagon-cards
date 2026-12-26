using System;
using System.Collections.Generic;
using System.Numerics;

namespace Octagon
{
    /// <summary>
    /// 看骨頭的角度，算出肩膀輔助骨該擺哪裡、每個修正形狀該開多少。
    /// 只用 System.Numerics，全部是 glTF 座標，不碰 Unity，所以可以在 Unity 外面測（unity/tools/rig_check）。
    /// 資料由 pipeline/stock_test/real/newbody/unity_glb.py 產生，算法要跟它一致。
    /// </summary>
    public sealed class FighterRigCore
    {
        /// <summary>骨頭在綁定姿勢的方向和位置。</summary>
        public struct Bind
        {
            public Quaternion Rotation;
            public Vector3 Position;
        }

        public struct Helper
        {
            public string Side;
            /// <summary>肩關節、上臂方向、肩胛支點。</summary>
            public Vector3 Joint, Arm, Blade;
        }

        /// <summary>手肘或膝蓋：彎到兩個角度時各有一個修正形狀。</summary>
        public struct Bend
        {
            public string Up, Mid;
            public Vector3 Axis, Direction;
            public float Angle0, Angle1;
        }

        public sealed class ShapeSet
        {
            public string Feature;
            public float Sigma;
            public int Dim;
            public float[] Centers, Weights;
            public int Count;
        }

        const float HeadShare = .5f, BladeShare = .3f, RaisedRelease = .9f, RaisedInset = .03f;
        const float Rad2Deg = 57.29578f;

        readonly Dictionary<string, Bind> binds;
        readonly Dictionary<string, Quaternion> local = new Dictionary<string, Quaternion>();
        readonly float clamp;
        readonly float[] feature = new float[32];
        float[] phi = new float[256];

        public FighterRigCore(Dictionary<string, Bind> binds, float clamp)
        {
            this.binds = binds;
            this.clamp = clamp;
        }

        /// <summary>設定骨頭目前的 localRotation。每格先設完再算。</summary>
        public void SetLocal(string bone, Quaternion rotation) => local[bone] = rotation;

        /// <summary>子骨相對父骨多轉了多少（綁定姿勢＝沒轉）。中間隔著的骨頭由上到下列出來。</summary>
        Quaternion Relative(string parent, params string[] chain)
        {
            var q = binds[parent].Rotation;
            foreach (var bone in chain) q *= local[bone];
            return Quaternion.Normalize(q * Quaternion.Conjugate(binds[chain[chain.Length - 1]].Rotation));
        }

        /// <summary>算三根肩膀輔助骨（父骨是鎖骨）的 localPosition、localRotation。</summary>
        public void SolveHelper(in Helper h, Vector3[] positions, Quaternion[] rotations)
        {
            var direction = Vector3.Transform(h.Arm, Relative(h.Side + "Shoulder", h.Side + "Arm"));
            var swing = FromTo(h.Arm, direction);
            var angle = MathF.Acos(Math.Clamp(Vector3.Dot(h.Arm, direction), -1f, 1f));
            var raised = direction.Y > h.Arm.Y ? Math.Clamp((angle - 1f) / .9f, 0f, 1f) : 0f;
            Place(h, 0, Quaternion.Slerp(Quaternion.Identity, swing, HeadShare * (1f - RaisedRelease * raised)), h.Joint, raised * RaisedInset, positions, rotations);
            Place(h, 1, swing, h.Joint, 0f, positions, rotations);
            Place(h, 2, Quaternion.Slerp(Quaternion.Identity, swing, BladeShare * (1f - raised)), h.Blade, 0f, positions, rotations);
        }

        void Place(in Helper h, int i, Quaternion rotation, Vector3 pivot, float inset, Vector3[] positions, Quaternion[] rotations)
        {
            var shoulder = binds[h.Side + "Shoulder"];
            var back = Quaternion.Conjugate(shoulder.Rotation);
            pivot.X -= MathF.Sign(h.Joint.X) * inset;
            positions[i] = Vector3.Transform(pivot - shoulder.Position, back);
            rotations[i] = Quaternion.Normalize(back * rotation);
        }

        public (float, float) SolveBend(in Bend b)
        {
            var bent = Vector3.Transform(b.Direction, Relative(b.Up, b.Mid));
            var side = Vector3.Cross(b.Axis, b.Direction);
            var angle = MathF.Max(0f, MathF.Atan2(Vector3.Dot(bent, side), Vector3.Dot(bent, b.Direction)) * Rad2Deg);
            var past = MathF.Max(0f, (angle - b.Angle0) / (b.Angle1 - b.Angle0));
            return (angle < b.Angle0 ? angle / b.Angle0 : MathF.Max(0f, 1f - past), MathF.Min(1.1f, past));
        }

        public void SolveShapes(ShapeSet set, float[] output)
        {
            var dim = set.Feature == "legs" ? LegFeatures() : ArmFeatures(set.Feature.Substring(3));
            if (dim != set.Dim) throw new InvalidOperationException("特徵數量跟資料不一樣：" + set.Feature);
            var centers = set.Centers.Length / dim;
            var rows = centers + dim + 1;
            if (phi.Length < rows) phi = new float[rows];
            var falloff = -1f / (2f * set.Sigma * set.Sigma);
            for (int c = 0, k = 0; c < centers; c++)
            {
                var d = 0f;
                for (var i = 0; i < dim; i++, k++)
                {
                    var e = feature[i] - set.Centers[k];
                    d += e * e;
                }
                phi[c] = MathF.Exp(d * falloff);
            }
            Array.Copy(feature, 0, phi, centers, dim);
            phi[rows - 1] = 1f;
            for (var s = 0; s < set.Count; s++)
            {
                var sum = 0f;
                for (var r = 0; r < rows; r++) sum += phi[r] * set.Weights[r * set.Count + s];
                output[s] = Math.Clamp(sum, -clamp, clamp);
            }
        }

        int ArmFeatures(string side)
        {
            var upper = Relative(side + "Shoulder", side + "Arm");
            var arm = Vector3.Normalize(binds[side + "ForeArm"].Position - binds[side + "Arm"].Position);
            var direction = Vector3.Transform(arm, upper);
            var roll = Quaternion.Conjugate(FromTo(arm, direction)) * upper;
            var twist = 2f * MathF.Atan2(roll.X * arm.X + roll.Y * arm.Y + roll.Z * arm.Z, roll.W);
            if (twist > MathF.PI) twist -= 2f * MathF.PI;
            if (twist < -MathF.PI) twist += 2f * MathF.PI;
            var n = Put(0, direction, 1f);
            feature[n++] = twist * .6f;
            n = Put(n, RotationVector(Relative(side + "Arm", side + "ForeArm")), .5f);
            return Put(n, RotationVector(Relative("Spine2", side + "Shoulder")), 1f);
        }

        int LegFeatures()
        {
            var n = Put(0, RotationVector(Relative("Hips", "LeftUpLeg")), 1f);
            n = Put(n, RotationVector(Relative("Hips", "RightUpLeg")), 1f);
            n = Put(n, RotationVector(Relative("LeftUpLeg", "LeftLeg")), .5f);
            n = Put(n, RotationVector(Relative("RightUpLeg", "RightLeg")), .5f);
            return Put(n, RotationVector(Relative("Hips", "Spine")), 1f);
        }

        int Put(int at, Vector3 v, float scale)
        {
            feature[at] = v.X * scale;
            feature[at + 1] = v.Y * scale;
            feature[at + 2] = v.Z * scale;
            return at + 3;
        }

        static Vector3 RotationVector(Quaternion q)
        {
            if (q.W < 0f) q = Quaternion.Negate(q);
            var v = new Vector3(q.X, q.Y, q.Z);
            var length = v.Length();
            return length < 1e-6f ? v * 2f : v * (2f * MathF.Atan2(length, q.W) / length);
        }

        static Quaternion FromTo(Vector3 a, Vector3 b)
        {
            var w = 1f + Vector3.Dot(a, b);
            if (w > 1e-6f)
            {
                var c = Vector3.Cross(a, b);
                return Quaternion.Normalize(new Quaternion(c.X, c.Y, c.Z, w));
            }
            return MathF.Abs(a.X) > MathF.Abs(a.Z)
                ? Quaternion.Normalize(new Quaternion(-a.Y, a.X, 0f, 0f))
                : Quaternion.Normalize(new Quaternion(0f, -a.Z, a.Y, 0f));
        }
    }
}
