using System.Security.Cryptography;

namespace Launcher;

internal static class ClientFiles
{
    /// <summary>
    /// Maps a manifest path to a full path inside the client folder, refusing anything that could escape it.
    /// </summary>
    public static string Resolve(string clientRoot, string relativePath)
    {
        string[] segments = relativePath.Split('/', '\\');
        if (string.IsNullOrWhiteSpace(relativePath) || Path.IsPathRooted(relativePath)
            || segments.Any(segment => segment is "" or "." or ".." || segment.Contains(':')))
        {
            throw new InvalidDataException($"The server sent an unsafe file path: {relativePath}");
        }

        string root = Path.GetFullPath(clientRoot);
        string fullPath = Path.GetFullPath(Path.Combine(root, Path.Combine(segments)));
        if (!fullPath.StartsWith(Path.TrimEndingDirectorySeparator(root) + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidDataException($"The server sent a file path outside the client folder: {relativePath}");
        }

        return fullPath;
    }

    /// <summary>The lowercase hex SHA-256 of a file, or null when it doesn't exist.</summary>
    public static string? Sha256OrNull(string fullPath)
    {
        if (!File.Exists(fullPath))
        {
            return null;
        }

        using FileStream stream = File.OpenRead(fullPath);
        return Convert.ToHexStringLower(SHA256.HashData(stream));
    }

    /// <summary>
    /// Removes Windows' "downloaded from the internet" mark, as Properties → Unblock does. Files extracted from a
    /// downloaded zip carry it, and Windows silently refuses to start a marked program that asks for admin rights,
    /// as the game client does.
    /// </summary>
    public static void Unblock(string fullPath)
    {
        if (OperatingSystem.IsWindows())
        {
            File.Delete(fullPath + ":Zone.Identifier");
        }
    }

    /// <summary>The URL of a patch file: each path segment escaped, under files/ beside the manifest.</summary>
    public static Uri FileUrl(Uri manifestUrl, string relativePath)
    {
        string escaped = string.Join('/', relativePath.Split('/').Select(Uri.EscapeDataString));
        return new Uri(manifestUrl, "files/" + escaped);
    }
}
