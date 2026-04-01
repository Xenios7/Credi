const DEFAULT_API_BASE_URL = "http://localhost:8000";

export const API_BASE_URL =
  typeof import.meta !== "undefined" && import.meta.env?.VITE_API_BASE_URL
    ? String(import.meta.env.VITE_API_BASE_URL)
    : DEFAULT_API_BASE_URL;

type JsonBody = Record<string, unknown>;

interface FetchOptions extends RequestInit {
  body?: JsonBody | BodyInit | null;
}

/**
 * Lightweight helper around fetch that applies the API base URL,
 * default JSON headers, and consistent error handling.
 */
export async function apiFetch<T>(path: string, options: FetchOptions = {}): Promise<T> {
  const url = path.startsWith("http")
    ? path
    : `${API_BASE_URL}${path.startsWith("/") ? path : `/${path}`}`;

  const headers = new Headers(options.headers ?? {});
  if (!headers.has("Content-Type") && options.body && typeof options.body === "object" && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const init: RequestInit = {
    ...options,
    headers,
    body:
      options.body && typeof options.body === "object" && !(options.body instanceof FormData)
        ? JSON.stringify(options.body)
        : (options.body as BodyInit | null | undefined),
  };

  const response = await fetch(url, init);
  if (!response.ok) {
    const message = await extractErrorMessage(response);
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

async function extractErrorMessage(response: Response): Promise<string | undefined> {
  try {
    const text = await response.text();
    if (!text) {
      return undefined;
    }
    try {
      const parsed = JSON.parse(text);
      if (parsed?.detail) {
        return Array.isArray(parsed.detail)
          ? parsed.detail.map((item: unknown) => String(item)).join(", ")
          : String(parsed.detail);
      }
      if (parsed?.message) {
        return String(parsed.message);
      }
    } catch {
      // not JSON, fall through
    }
    return text;
  } catch {
    return undefined;
  }
}
