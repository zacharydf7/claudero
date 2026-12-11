import { extname } from "node:path";

export const MAX_FILES = 4;
export const MAX_FILE_MB = 5;
export const MAX_FILE_BYTES = MAX_FILE_MB * 1024 * 1024;
const NAME_MAX = 100;

export const PDF = "application/pdf";
export const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
export const TEXT = "text/plain; charset=utf-8";

/** An uploaded file, before it is stored. */
export interface NewFile {
  name: string;
  contentType: string;
  data: Uint8Array;
}

/** A stored file, without its bytes. commentId is null for a file on the item itself. */
export interface Attachment {
  id: number;
  commentId: number | null;
  name: string;
  contentType: string;
}

export const isImage = (file: { contentType: string }) => file.contentType.startsWith("image/");

const ascii = (data: Uint8Array, start: number, end: number) => String.fromCharCode(...data.subarray(start, end));

const utf8 = new TextDecoder("utf-8", { fatal: true });

/** The image type from the file's first bytes, or null when it isn't a PNG, JPEG, GIF or WebP. */
export function imageType(data: Uint8Array): string | null {
  if (data[0] === 0x89 && ascii(data, 1, 8) === "PNG\r\n\x1a\n") return "image/png";
  if (data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff) return "image/jpeg";
  if (ascii(data, 0, 6) === "GIF87a" || ascii(data, 0, 6) === "GIF89a") return "image/gif";
  if (ascii(data, 0, 4) === "RIFF" && ascii(data, 8, 12) === "WEBP") return "image/webp";
  return null;
}

/**
 * The file's type from its bytes, or null when it isn't an image or a supported document. A document's name must also
 * have the matching extension: a PDF named .pdf, a Word document (a zip named .docx that holds word/document.xml), or
 * UTF-8 text without NUL bytes named .txt or .md.
 */
export function fileType(name: string, data: Uint8Array): string | null {
  const image = imageType(data);
  if (image) return image;
  const extension = extname(name).toLowerCase();
  if (extension === ".pdf" && ascii(data, 0, 5) === "%PDF-") return PDF;
  if (extension === ".docx" && ascii(data, 0, 4) === "PK\x03\x04" &&
      Buffer.from(data.buffer, data.byteOffset, data.byteLength).includes("word/document.xml")) return DOCX;
  if ((extension === ".txt" || extension === ".md") && !data.includes(0)) {
    try {
      utf8.decode(data);
      return TEXT;
    } catch {
      return null;
    }
  }
  return null;
}

/**
 * Validates the files of a form's file field (a File, an array of them, or nothing). The type comes from the bytes,
 * not from what the browser claims. An empty file input sends one nameless, empty file, which is skipped.
 */
export async function parseFiles(value: unknown): Promise<NewFile[] | { error: string }> {
  const files = (Array.isArray(value) ? value : [value]).filter(
    (file): file is File => file instanceof File && (file.size > 0 || file.name !== ""));
  if (files.length > MAX_FILES) return { error: `Attach at most ${MAX_FILES} files.` };
  const parsed: NewFile[] = [];
  for (const file of files) {
    if (file.size > MAX_FILE_BYTES) return { error: `${file.name} is over ${MAX_FILE_MB} MB.` };
    const data = new Uint8Array(await file.arrayBuffer());
    const contentType = fileType(file.name, data);
    if (!contentType) {
      return { error: `${file.name} isn't an image (PNG, JPEG, GIF, WebP), a PDF, a Word document (.docx) or a text ` +
        "file (.txt, .md)." };
    }
    // A long name is shortened before its extension, so the extension survives and the download keeps its type.
    const extension = extname(file.name);
    const base = file.name.slice(0, file.name.length - extension.length).slice(0, NAME_MAX - extension.length);
    parsed.push({ name: (base + extension).slice(0, NAME_MAX) || "file", contentType, data });
  }
  return parsed;
}
