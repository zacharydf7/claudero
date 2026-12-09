namespace Launcher.Tests;

[TestClass]
public sealed class PatchPlanTests
{
    private static readonly PatchManifest Manifest = new("ragexe.exe",
    [
        new PatchFile("data/clientinfo.xml", 10, "aaaa"),
        new PatchFile("System/itemInfo.lua", 20, "bbbb"),
        new PatchFile("data/new.bmp", 30, "cccc"),
    ]);

    [TestMethod]
    public void Create_ShouldDownloadMissingAndChangedFilesOnly_WhenSomeFilesMatch()
    {
        Dictionary<string, string> local = new() { ["data/clientinfo.xml"] = "AAAA", ["System/itemInfo.lua"] = "old" };

        PatchPlan plan = PatchPlan.Create(Manifest, new LauncherState([]), path => local.GetValueOrDefault(path));

        CollectionAssert.AreEqual(new[] { "System/itemInfo.lua", "data/new.bmp" }, plan.Downloads.Select(file => file.Path).ToArray());
        Assert.IsEmpty(plan.Deletions);
    }

    [TestMethod]
    public void Create_ShouldDeleteOnlyPreviouslyInstalledFiles_WhenManifestNoLongerListsThem()
    {
        LauncherState previous = new(["DATA/CLIENTINFO.XML", "data/retired.bmp"]);

        PatchPlan plan = PatchPlan.Create(Manifest, previous, _ => null);

        CollectionAssert.AreEqual(new[] { "data/retired.bmp" }, plan.Deletions.ToArray());
    }
}
