using System.Text.Json.Serialization;

namespace Launcher;

/// <summary>What the server says the client should contain, published as manifest.json beside the patch files.</summary>
/// <param name="Executable">The game client to start once patching is done, relative to the client folder.</param>
/// <param name="Files">Every file the launcher manages; anything it installed earlier that's no longer listed is removed.</param>
internal sealed record PatchManifest(string Executable, IReadOnlyList<PatchFile> Files);

/// <param name="Path">Relative to the client folder, with forward slashes.</param>
internal sealed record PatchFile(string Path, long Size, string Sha256);

/// <summary>Remembers which files the launcher installed, so it only ever deletes its own files.</summary>
internal sealed record LauncherState(IReadOnlyList<string> Installed);

/// <param name="ManifestUrl">The address of manifest.json; patch files are under files/ beside it.</param>
internal sealed record LauncherConfig(string ManifestUrl);

[JsonSourceGenerationOptions(PropertyNamingPolicy = JsonKnownNamingPolicy.CamelCase, WriteIndented = true)]
[JsonSerializable(typeof(PatchManifest))]
[JsonSerializable(typeof(LauncherState))]
[JsonSerializable(typeof(LauncherConfig))]
internal sealed partial class LauncherJson : JsonSerializerContext;
