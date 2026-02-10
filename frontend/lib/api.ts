import { toast } from "sonner"
import { signOut } from "./auth-client"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

interface FetchOptions extends RequestInit {
  skipAuth?: boolean
}

// Cached token to avoid repeated server calls
let _cachedToken: string | null = null
let _cacheTimestamp = 0
const CACHE_TTL = 60 * 1000 // 1 minute

/**
 * Retrieves the session token via the server-side API route.
 * The httpOnly session cookie is read server-side and the token is returned.
 */
async function getAuthToken(): Promise<string | null> {
  if (typeof window === "undefined") {
    return null
  }

  // Return cached token if still valid
  if (_cachedToken && Date.now() - _cacheTimestamp < CACHE_TTL) {
    return _cachedToken
  }

  try {
    const res = await fetch("/api/session-token", { credentials: "include" })
    if (res.ok) {
      const data = await res.json()
      _cachedToken = data.token
      _cacheTimestamp = Date.now()
      return data.token
    }
  } catch {
    // Server unavailable
  }

  _cachedToken = null
  return null
}

/**
 * Clears the cached auth token (call on sign-out).
 */
export function clearAuthTokenCache() {
  _cachedToken = null
  _cacheTimestamp = 0
}

/**
 * Core API client function with authentication and error handling.
 *
 * Security Features:
 * - Auto-attaches Bearer token to authenticated requests
 * - 401 handling: signs out user and redirects to login
 * - 403 handling: shows forbidden error
 * - Network error handling with user-friendly messages
 *
 * @param endpoint - API endpoint path (e.g., "/todos")
 * @param options - Fetch options with optional skipAuth flag
 * @returns Parsed JSON response
 * @throws Error on network failure or non-OK responses
 */
export async function apiClient<T>(
  endpoint: string,
  options: FetchOptions = {}
): Promise<T> {
  const { skipAuth = false, ...fetchOptions } = options

  const headers = new Headers(fetchOptions.headers)
  headers.set("Content-Type", "application/json")

  // Attach Authorization header if not skipped and token exists
  if (!skipAuth) {
    const token = await getAuthToken()
    if (token) {
      headers.set("Authorization", `Bearer ${token}`)
    }
  }

  try {
    const url = `${API_URL}${endpoint}`;
    console.log('[apiClient] Fetch request:', {
      url,
      method: fetchOptions.method || 'GET',
      headers: Object.fromEntries(headers.entries()),
      body: fetchOptions.body,
    });

    const response = await fetch(url, {
      ...fetchOptions,
      headers,
      credentials: 'omit', // Don't send frontend cookies to backend
      mode: 'cors',
    });

    console.log('[apiClient] Fetch response:', {
      url,
      status: response.status,
      statusText: response.statusText,
      ok: response.ok,
    });

    // HTTP 401 Unauthorized: Invalid/expired token
    if (response.status === 401) {
      clearAuthTokenCache()
      toast.error("Session expired. Please login again.")
      await signOut()
      window.location.href = "/login"
      throw new Error("Unauthorized")
    }

    // HTTP 403 Forbidden: Valid token but insufficient permissions
    if (response.status === 403) {
      toast.error("You don't have permission to access this resource.")
      throw new Error("Forbidden")
    }

    // Other non-OK responses
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      const message = errorData.detail || errorData.message || "An error occurred"
      toast.error(message)
      throw new Error(message)
    }

    // 204 No Content has no body — don't try to parse JSON
    if (response.status === 204) {
      return undefined as T
    }

    return response.json()
  } catch (error) {
    // Network errors (no response from server)
    if (error instanceof TypeError && error.message === "Failed to fetch") {
      toast.error("Network error. Please check your connection.")
    }
    throw error
  }
}

/**
 * Convenience methods for common HTTP verbs.
 * All methods automatically handle authentication, errors, and user notifications.
 */
export const api = {
  /**
   * GET request - retrieve data
   */
  get: <T>(endpoint: string, options?: FetchOptions) =>
    apiClient<T>(endpoint, { ...options, method: "GET" }),

  /**
   * POST request - create new resource
   */
  post: <T>(endpoint: string, data: unknown, options?: FetchOptions) =>
    apiClient<T>(endpoint, {
      ...options,
      method: "POST",
      body: JSON.stringify(data)
    }),

  /**
   * PUT request - replace entire resource
   */
  put: <T>(endpoint: string, data: unknown, options?: FetchOptions) =>
    apiClient<T>(endpoint, {
      ...options,
      method: "PUT",
      body: JSON.stringify(data)
    }),

  /**
   * PATCH request - partial update
   */
  patch: <T>(endpoint: string, data?: unknown, options?: FetchOptions) =>
    apiClient<T>(endpoint, {
      ...options,
      method: "PATCH",
      body: data ? JSON.stringify(data) : undefined
    }),

  /**
   * DELETE request - remove resource
   */
  delete: <T>(endpoint: string, options?: FetchOptions) =>
    apiClient<T>(endpoint, { ...options, method: "DELETE" }),

  /**
   * CHAT methods for the AI chatbot
   */
  chat: {
    /**
     * Send a message to the chatbot
     */
    post: async (userId: string, message: string, conversationId?: number) => {
      console.log('[api.chat.post] Called with:', { userId, message, conversationId });
      const payload = { message, conversation_id: conversationId };
      console.log('[api.chat.post] Request payload:', payload);
      const endpoint = `/api/${userId}/chat`;
      console.log('[api.chat.post] Endpoint:', endpoint);

      const result = await apiClient(`/api/${userId}/chat`, {
        method: "POST",
        body: JSON.stringify(payload)
      });

      console.log('[api.chat.post] Response:', result);
      return result;
    },

    /**
     * Get the latest conversation for a user
     */
    getLatestConversation: async (userId: string) => {
      return apiClient<number | null>(`/api/${userId}/conversations`, {
        method: "GET"
      });
    },

    /**
     * Get messages for a specific conversation
     */
    getMessages: async (userId: string, conversationId: number) => {
      return apiClient<{id: number, role: string, content: string, created_at: string}[]>(
        `/api/${userId}/conversations/${conversationId}/messages`,
        { method: "GET" }
      );
    }
  }
}