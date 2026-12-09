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

    using HttpClient http = new() { Timeout = TimeSpan.FromMinutes(5) };
    PatchManifest manifest = await new Patcher(http, clientRoot, Console.Out).UpdateAsync(new Uri(config.ManifestUrl), CancellationToken.None);

    Console.WriteLine("Starting the game...");
    Process.Start(new ProcessStartInfo(ClientFiles.Resolve(clientRoot, manifest.Executable))
    {
        WorkingDirectory = clientRoot,
        UseShellExecute = true,
    });
    return 0;
}
catch (Exception exception) when (exception is HttpRequestException or TaskCanceledException or IOException
    or InvalidDataException or JsonException or UnauthorizedAccessException)
{
    Console.WriteLine();
    Console.WriteLine($"Couldn't update the game: {exception.Message}");
    Console.WriteLine("Check your internet connection and try again. Press any key to close.");
    Console.ReadKey(intercept: true);
    return 1;
}
