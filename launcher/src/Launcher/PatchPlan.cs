namespace Launcher;

/// <param name="Downloads">Files that are missing or differ from the manifest.</param>
/// <param name="Deletions">Files the launcher installed earlier that the manifest no longer lists.</param>
internal sealed record PatchPlan(IReadOnlyList<PatchFile> Downloads, IReadOnlyList<string> Deletions)
{
    public static PatchPlan Create(PatchManifest manifest, LauncherState previous, Func<string, string?> localSha256)
    {
        List<PatchFile> downloads = manifest.Files
            .Where(file => !string.Equals(localSha256(file.Path), file.Sha256, StringComparison.OrdinalIgnoreCase))
            .ToList();
        HashSet<string> listed = manifest.Files.Select(file => file.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
        List<string> deletions = previous.Installed.Where(path => !listed.Contains(path)).ToList();
        return new PatchPlan(downloads, deletions);
    }
}
