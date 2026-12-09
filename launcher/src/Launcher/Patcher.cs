using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text.Json;

namespace Launcher;

/// <summary>Brings the client folder in line with the server's manifest.</summary>
internal sealed class Patcher(HttpClient http, string clientRoot, TextWriter log)
{
    public const string StateFileName = "launcher-state.json";

    /// <summary>Downloads changed files, removes retired ones, and returns the manifest that now applies.</summary>
    public async Task<PatchManifest> UpdateAsync(Uri manifestUrl, CancellationToken cancellationToken)
    {
        log.WriteLine("Checking for updates...");
        PatchManifest manifest = await http.GetFromJsonAsync(manifestUrl, LauncherJson.Default.PatchManifest, cancellationToken)
            ?? throw new InvalidDataException("The server sent an empty manifest.");
        ClientFiles.Resolve(clientRoot, manifest.Executable);

        LauncherState previous = ReadState();
        PatchPlan plan = PatchPlan.Create(manifest, previous,
            path => ClientFiles.Sha256OrNull(ClientFiles.Resolve(clientRoot, path)));

        foreach (PatchFile file in plan.Downloads)
        {
            log.WriteLine($"Downloading {file.Path} ({FormatSize(file.Size)})");
            await DownloadAsync(manifestUrl, file, cancellationToken);
        }

        foreach (string path in plan.Deletions)
        {
            log.WriteLine($"Removing {path}");
            File.Delete(ClientFiles.Resolve(clientRoot, path));
        }

        WriteState(new LauncherState(manifest.Files.Select(file => file.Path).ToList()));
        log.WriteLine(plan.Downloads.Count + plan.Deletions.Count == 0 ? "Already up to date." : "Update complete.");
        return manifest;
    }

    private async Task DownloadAsync(Uri manifestUrl, PatchFile file, CancellationToken cancellationToken)
    {
        string target = ClientFiles.Resolve(clientRoot, file.Path);
        string partial = target + ".download";
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);

        using (HttpResponseMessage response = await http.GetAsync(ClientFiles.FileUrl(manifestUrl, file.Path),
            HttpCompletionOption.ResponseHeadersRead, cancellationToken))
        {
            response.EnsureSuccessStatusCode();
            await using Stream body = await response.Content.ReadAsStreamAsync(cancellationToken);
            await using FileStream output = File.Create(partial);
            await body.CopyToAsync(output, cancellationToken);
        }

        string? actual = ClientFiles.Sha256OrNull(partial);
        if (!string.Equals(actual, file.Sha256, StringComparison.OrdinalIgnoreCase))
        {
            File.Delete(partial);
            throw new InvalidDataException($"{file.Path} didn't match the server's checksum; try again.");
        }

        File.Move(partial, target, overwrite: true);
    }

    private LauncherState ReadState()
    {
        string path = Path.Combine(clientRoot, StateFileName);
        if (!File.Exists(path))
        {
            return new LauncherState([]);
        }

        try
        {
            return JsonSerializer.Deserialize(File.ReadAllText(path), LauncherJson.Default.LauncherState) ?? new LauncherState([]);
        }
        catch (JsonException)
        {
            // A damaged state file only means files retired from the manifest stay behind; patching still works.
            return new LauncherState([]);
        }
    }

    private void WriteState(LauncherState state)
    {
        File.WriteAllText(Path.Combine(clientRoot, StateFileName), JsonSerializer.Serialize(state, LauncherJson.Default.LauncherState));
    }

    private static string FormatSize(long bytes) => bytes switch
    {
        < 1024 => $"{bytes} B",
        < 1024 * 1024 => $"{bytes / 1024.0:0.#} KB",
        _ => $"{bytes / (1024.0 * 1024):0.#} MB",
    };
}
