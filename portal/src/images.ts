export const MAX_IMAGES = 4;
export const MAX_IMAGE_MB = 5;
export const MAX_IMAGE_BYTES = MAX_IMAGE_MB * 1024 * 1024;
const NAME_MAX = 100;

/** An uploaded image, before it is stored. */
export interface NewImage {
  name: string;
  contentType: string;
  data: Uint8Array;
}

/** A stored image, without its bytes. commentId is null for an image on the item itself. */
export interface Attachment {
  id: number;
  commentId: number | null;
  name: string;
}

const ascii = (data: Uint8Array, start: number, end: number) => String.fromCharCode(...data.subarray(start, end));

/** The image type from the file's first bytes, or null when it isn't a PNG, JPEG, GIF or WebP. */
export function imageType(data: Uint8Array): string | null {
  if (data[0] === 0x89 && ascii(data, 1, 8) === "PNG\r\n\x1a\n") return "image/png";
  if (data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff) return "image/jpeg";
  if (ascii(data, 0, 6) === "GIF87a" || ascii(data, 0, 6) === "GIF89a") return "image/gif";
  if (ascii(data, 0, 4) === "RIFF" && ascii(data, 8, 12) === "WEBP") return "image/webp";
  return null;
}

/**
 * Validates the files of a form's image field (a File, an array of them, or nothing). The type comes from the bytes,
 * not from what the browser claims. An empty file input sends one nameless, empty file, which is skipped.
 */
export async function parseImages(value: unknown): Promise<NewImage[] | { error: string }> {
  const files = (Array.isArray(value) ? value : [value]).filter(
    (file): file is File => file instanceof File && (file.size > 0 || file.name !== ""));
  if (files.length > MAX_IMAGES) return { error: `Attach at most ${MAX_IMAGES} images.` };
  const images: NewImage[] = [];
  for (const file of files) {
    if (file.size > MAX_IMAGE_BYTES) return { error: `${file.name} is over ${MAX_IMAGE_MB} MB.` };
    const data = new Uint8Array(await file.arrayBuffer());
    const contentType = imageType(data);
    if (!contentType) return { error: `${file.name} isn't a PNG, JPEG, GIF or WebP image.` };
    images.push({ name: file.name.slice(0, NAME_MAX) || "image", contentType, data });
  }
  return images;
}
