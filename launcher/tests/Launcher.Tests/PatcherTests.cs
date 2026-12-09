using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

namespace Launcher.Tests;

[TestClass]
public sealed class PatcherTests
{
    private static readonly Uri ManifestUrl = new("https://server.test/patch/manifest.json");

    private string _clientRoot = null!;

    [TestInitialize]
    public void CreateClientFolder()
    {
        _clientRoot = Directory.CreateTempSubdirectory("launcher-test-").FullName;
    }

    [TestCleanup]
    public void DeleteClientFolder()
    {
        Directory.Delete(_clientRoot, recursive: true);
    }

    [TestMethod]
    public async Task UpdateAsync_ShouldInstallFilesAndRecordThem_WhenClientIsFresh()
    {
        FakeServer server = new FakeServer().WithFile("data/clientinfo.xml", "<address>1.2.3.4</address>");

        PatchManifest manifest = await CreatePatcher(server).UpdateAsync(ManifestUrl, CancellationToken.None);

        Assert.AreEqual("ragexe.exe", manifest.Executable);
        Assert.AreEqual("<address>1.2.3.4</address>", File.ReadAllText(Path.Combine(_clientRoot, "data", "clientinfo.xml")));
        Assert.Contains("data/clientinfo.xml", File.ReadAllText(Path.Combine(_clientRoot, Patcher.StateFileName)));
    }

    [TestMethod]
    public async Task UpdateAsync_ShouldSkipDownloadsAndRemoveRetiredFiles_WhenRunAgainAfterManifestChanges()
    {
        FakeServer server = new FakeServer().WithFile("data/clientinfo.xml", "info").WithFile("data/old.bmp", "old");
        await CreatePatcher(server).UpdateAsync(ManifestUrl, CancellationToken.None);
        server.RemoveFile("data/old.bmp");
        server.Requests.Clear();

        await CreatePatcher(server).UpdateAsync(ManifestUrl, CancellationToken.None);

        CollectionAssert.AreEqual(new[] { "/patch/manifest.json" }, server.Requests);
        Assert.IsFalse(File.Exists(Path.Combine(_clientRoot, "data", "old.bmp")));
        Assert.IsTrue(File.Exists(Path.Combine(_clientRoot, "data", "clientinfo.xml")));
    }

    [TestMethod]
    public async Task UpdateAsync_ShouldKeepExistingFileAndThrow_WhenDownloadFailsChecksum()
    {
        string target = Path.Combine(_clientRoot, "data", "clientinfo.xml");
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        File.WriteAllText(target, "working copy");
        FakeServer server = new FakeServer().WithFile("data/clientinfo.xml", "expected", servedContent: "corrupted");

        await Assert.ThrowsExactlyAsync<InvalidDataException>(() => CreatePatcher(server).UpdateAsync(ManifestUrl, CancellationToken.None));

        Assert.AreEqual("working copy", File.ReadAllText(target));
        Assert.IsFalse(File.Exists(target + ".download"));
    }

    [TestMethod]
    public async Task UpdateAsync_ShouldThrowBeforeDownloading_WhenManifestPathEscapesClientFolder()
    {
        FakeServer server = new FakeServer().WithFile("../evil.txt", "evil");

        await Assert.ThrowsExactlyAsync<InvalidDataException>(() => CreatePatcher(server).UpdateAsync(ManifestUrl, CancellationToken.None));

        Assert.IsFalse(File.Exists(Path.Combine(Path.GetDirectoryName(_clientRoot)!, "evil.txt")));
    }

    private Patcher CreatePatcher(FakeServer server) => new(new HttpClient(server), _clientRoot, TextWriter.Null);

    /// <summary>Serves a manifest for its files and the files themselves, and records every request path.</summary>
    private sealed class FakeServer : HttpMessageHandler
    {
        private readonly Dictionary<string, (string Content, string Served)> _files = [];

        public List<string> Requests { get; } = [];

        public FakeServer WithFile(string path, string content, string? servedContent = null)
        {
            _files[path] = (content, servedContent ?? content);
            return this;
        }

        public void RemoveFile(string path) => _files.Remove(path);

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            string path = request.RequestUri!.AbsolutePath;
            Requests.Add(path);
            if (path == "/patch/manifest.json")
            {
                List<PatchFile> files = _files.Select(file => new PatchFile(file.Key, file.Value.Content.Length,
                    Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(file.Value.Content))))).ToList();
                return Respond(JsonSerializer.Serialize(new PatchManifest("ragexe.exe", files), LauncherJson.Default.PatchManifest));
            }

            string filePath = Uri.UnescapeDataString(path["/patch/files/".Length..]);
            return _files.TryGetValue(filePath, out var file)
                ? Respond(file.Served)
                : Task.FromResult(new HttpResponseMessage(HttpStatusCode.NotFound));
        }

        private static Task<HttpResponseMessage> Respond(string content) =>
            Task.FromResult(new HttpResponseMessage(HttpStatusCode.OK) { Content = new StringContent(content) });
    }
}
