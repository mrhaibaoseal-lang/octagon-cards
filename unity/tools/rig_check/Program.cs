using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Text.Json;
using Octagon;

// 在 Unity 外面跑 FighterRigCore：讀每個姿勢的骨頭角度，寫出輔助骨和形狀，交給 unity_check.py 跟試看頁比。
// 用法：rig_check 名字_rig.json 輸入.bin 輸出.bin（float32；輸入每姿勢＝bones 順序的 xyzw，輸出見下面）
var file = JsonDocument.Parse(File.ReadAllText(args[0])).RootElement;
float[] Floats(JsonElement e) => e.EnumerateArray().Select(x => x.GetSingle()).ToArray();
Vector3 Vec(JsonElement e) { var f = Floats(e); return new Vector3(f[0], f[1], f[2]); }

var names = new List<string>();
var binds = new Dictionary<string, FighterRigCore.Bind>();
foreach (var b in file.GetProperty("bones").EnumerateArray())
{
    var q = Floats(b.GetProperty("rotation"));
    names.Add(b.GetProperty("name").GetString()!);
    binds[names[^1]] = new FighterRigCore.Bind { Rotation = new Quaternion(q[0], q[1], q[2], q[3]), Position = Vec(b.GetProperty("position")) };
}
var core = new FighterRigCore(binds, file.GetProperty("clamp").GetSingle());
var helpers = file.GetProperty("helpers").EnumerateArray().Select(h => new FighterRigCore.Helper { Side = h.GetProperty("side").GetString()!, Joint = Vec(h.GetProperty("c")), Arm = Vec(h.GetProperty("a")), Blade = Vec(h.GetProperty("p")) }).ToArray();
var bends = file.GetProperty("bends").EnumerateArray().Select(b => { var a = Floats(b.GetProperty("ang")); return new FighterRigCore.Bend { Up = b.GetProperty("up").GetString()!, Mid = b.GetProperty("mid").GetString()!, Axis = Vec(b.GetProperty("axis")), Direction = Vec(b.GetProperty("dir")), Angle0 = a[0], Angle1 = a[1] }; }).ToArray();
var sets = file.GetProperty("sets").EnumerateArray().Select(s => new FighterRigCore.ShapeSet { Feature = s.GetProperty("feature").GetString()!, Sigma = s.GetProperty("sigma").GetSingle(), Dim = s.GetProperty("dim").GetInt32(), Centers = Floats(s.GetProperty("centers")), Weights = Floats(s.GetProperty("weights")), Count = s.GetProperty("shapes").GetArrayLength() }).ToArray();

var data = File.ReadAllBytes(args[1]);
var input = new float[data.Length / 4];
Buffer.BlockCopy(data, 0, input, 0, data.Length);
using var output = new BinaryWriter(File.Create(args[2]));
var positions = new Vector3[3];
var rotations = new Quaternion[3];
var clock = System.Diagnostics.Stopwatch.StartNew();
var poses = input.Length / (names.Count * 4);
for (int p = 0, k = 0; p < poses; p++)
{
    foreach (var n in names) { core.SetLocal(n, new Quaternion(input[k], input[k + 1], input[k + 2], input[k + 3])); k += 4; }
    foreach (var h in helpers)
    {
        core.SolveHelper(h, positions, rotations);
        for (var i = 0; i < 3; i++)
            foreach (var v in new[] { positions[i].X, positions[i].Y, positions[i].Z, rotations[i].X, rotations[i].Y, rotations[i].Z, rotations[i].W }) output.Write(v);
    }
    foreach (var b in bends) { var (x, y) = core.SolveBend(b); output.Write(x); output.Write(y); }
    foreach (var s in sets) { var o = new float[s.Count]; core.SolveShapes(s, o); foreach (var v in o) output.Write(v); }
}
Console.WriteLine($"{poses} 個姿勢，每個 {clock.Elapsed.TotalMilliseconds / poses:F3} 毫秒");
