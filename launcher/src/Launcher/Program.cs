using System.ComponentModel;
using System.Diagnostics;
using System.Text.Json;
using Launcher;

// Updates the game client from the server, then starts it. Lives in the client folder beside launcher.json.
string clientRoot = AppContext.BaseDirectory;

try
{
    string configPath = Path.Combine(clientRoot, "launcher.json");
    LauncherConfig config = JsonSerializer.Deserialize(File.ReadAllText(configPath), LauncherJson.Default.LauncherConfig)
        ?? throw new InvalidDataException("launcher.json is empty.");
    Uri manifestUrl = new(config.ManifestUrl);

    using HttpClient http = new() { Timeout = TimeSpan.FromMinutes(5) };
    PatchManifest manifest = await new Patcher(http, clientRoot, Console.Out).UpdateAsync(manifestUrl, CancellationToken.None);

    // Windows Security often flags the modified game client and deletes it, so explain that instead of failing.
    string executable = ClientFiles.Resolve(clientRoot, manifest.Executable);
    if (!File.Exists(executable))
    {
        Console.WriteLine();
        Console.WriteLine($"The game ({manifest.Executable}) is missing from this folder. Windows Security usually removes it.");
        Console.WriteLine($"See \"Fixing a missing game\" at {new Uri(manifestUrl, "/download")} to restore it.");
        return Fail();
    }

    ClientFiles.Unblock(executable);
    Console.WriteLine("Starting the game...");
    Process.Start(new ProcessStartInfo(executable) { WorkingDirectory = clientRoot, UseShellExecute = true });
    return 0;
}
catch (Exception exception) when (exception is HttpRequestException or TaskCanceledException or IOException
    or InvalidDataException or JsonException or UnauthorizedAccessException or Win32Exception)
{
    Console.WriteLine();
    Console.WriteLine(exception is Win32Exception
        ? $"Couldn't start the game: {exception.Message}"
        : $"Couldn't update the game: {exception.Message}");
    return Fail();
}

static int Fail()
{
    Console.WriteLine("Press any key to close.");
    if (!Console.IsInputRedirected)
    {
        Console.ReadKey(intercept: true);
    }

    return 1;
}
