namespace Launcher.Tests;

[TestClass]
public sealed class ClientFilesTests
{
    private static readonly string Root = Path.Combine(Path.GetTempPath(), "client");

    [TestMethod]
    public void Resolve_ShouldReturnPathInsideClientFolder_WhenGivenNestedForwardSlashPath()
    {
        string resolved = ClientFiles.Resolve(Root, "data/texture/item.bmp");

        Assert.AreEqual(Path.Combine(Root, "data", "texture", "item.bmp"), resolved);
    }

    [TestMethod]
    [DataRow("../outside.txt")]
    [DataRow("data/../../outside.txt")]
    [DataRow("data//item.bmp")]
    [DataRow("./data/item.bmp")]
    [DataRow("C:/Windows/notepad.exe")]
    [DataRow("C:notepad.exe")]
    [DataRow("/etc/passwd")]
    [DataRow("")]
    public void Resolve_ShouldThrow_WhenGivenPathThatCouldEscapeClientFolder(string path)
    {
        Assert.ThrowsExactly<InvalidDataException>(() => ClientFiles.Resolve(Root, path));
    }

    [TestMethod]
    public void FileUrl_ShouldEscapeEachSegment_WhenGivenSpacesAndKoreanNames()
    {
        Uri url = ClientFiles.FileUrl(new Uri("https://1-2-3-4.sslip.io/patch/manifest.json"), "data/texture/유저인터페이스/my item.bmp");

        Assert.AreEqual(
            "https://1-2-3-4.sslip.io/patch/files/data/texture/%EC%9C%A0%EC%A0%80%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4/my%20item.bmp",
            url.AbsoluteUri);
    }

    [TestMethod]
    [OSCondition(OperatingSystems.Windows)]
    public void Unblock_ShouldRemoveInternetMarkAndKeepContent_WhenFileWasDownloaded()
    {
        string file = Path.Combine(Directory.CreateTempSubdirectory("unblock-").FullName, "game.exe");
        File.WriteAllText(file, "game");
        File.WriteAllText(file + ":Zone.Identifier", "[ZoneTransfer]\r\nZoneId=3\r\n");
        Assert.IsTrue(File.Exists(file + ":Zone.Identifier"));

        ClientFiles.Unblock(file);

        Assert.IsFalse(File.Exists(file + ":Zone.Identifier"));
        Assert.AreEqual("game", File.ReadAllText(file));
        Directory.Delete(Path.GetDirectoryName(file)!, recursive: true);
    }

    [TestMethod]
    public void Sha256OrNull_ShouldReturnNull_WhenFileDoesNotExist()
    {
        Assert.IsNull(ClientFiles.Sha256OrNull(Path.Combine(Root, Guid.NewGuid().ToString())));
    }
}
