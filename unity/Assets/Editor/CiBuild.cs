using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// GitHub Actions 呼叫的打包入口：輸出 iOS 的 Xcode 專案（未簽名）。
/// 見 .github/workflows/unity-ios.yml
public static class CiBuild
{
    public static void Ios()
    {
        PlayerSettings.bundleVersion = Arg("-appVersion") ?? PlayerSettings.bundleVersion;
        PlayerSettings.iOS.buildNumber = Arg("-iosBuildNumber") ?? "1";
        PlayerSettings.iOS.appleEnableAutomaticSigning = false;
        PlayerSettings.SetScriptingBackend(NamedBuildTarget.iOS, ScriptingImplementation.IL2CPP);

        BuildReport report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
            locationPathName = Arg("-customBuildPath") ?? "ios-build",
            target = BuildTarget.iOS,
            targetGroup = BuildTargetGroup.iOS,
            options = BuildOptions.None,
        });

        Debug.Log($"[CiBuild] {report.summary.result}, errors {report.summary.totalErrors}, {report.summary.totalTime}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("iOS build failed");
    }

    static string Arg(string name)
    {
        string[] args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, name);
        return i >= 0 && i + 1 < args.Length && args[i + 1].Length > 0 ? args[i + 1] : null;
    }
}
