/**
 * Tenant Utilities
 * Handles subdomain-based tenant routing
 */

/**
 * Get tenant subdomain from current hostname
 * Examples:
 *   company1.localhost:3000 -> company1
 *   company1.app.com -> company1
 *   localhost:3000 -> null
 */
export function getTenantFromHost(): string | null {
  if (typeof window === 'undefined') {
    return null;
  }

  const hostname = window.location.hostname;
  const parts = hostname.split('.');

  // Handle localhost with subdomain (e.g., company1.localhost)
  if (hostname.includes('localhost') || hostname.includes('127.0.0.1')) {
    // If first part is not localhost/127, it's the subdomain
    if (parts.length > 1 && !['localhost', '127', '0', '1'].includes(parts[0])) {
      return parts[0];
    }
    return null;
  }

  // For production domains, subdomain is first part if more than 2 parts
  // e.g., company1.app.com -> company1
  if (parts.length >= 3) {
    return parts[0];
  }

  return null;
}

/**
 * Get API base URL with tenant support
 * If subdomain exists, includes it in the request header
 */
export function getApiBaseUrl(): string {
  const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api';
  return baseUrl;
}

/**
 * Get headers with tenant subdomain
 */
export function getTenantHeaders(): Record<string, string> {
  const subdomain = getTenantFromHost();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  // Add tenant subdomain header if available
  if (subdomain) {
    headers['X-Tenant-Subdomain'] = subdomain;
  }

  // Add auth token if available
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access_token');
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }

  return headers;
}

/**
 * Build tenant-specific URL
 * For development: company1.localhost:3000
 * For production: company1.app.com
 */
export function buildTenantUrl(subdomain: string, path: string = ''): string {
  if (typeof window === 'undefined') {
    return path;
  }

  const protocol = window.location.protocol;
  const hostname = window.location.hostname;
  const port = window.location.port;

  // Handle localhost
  if (hostname.includes('localhost') || hostname.includes('127.0.0.1')) {
    const baseHost = hostname.includes('localhost') ? 'localhost' : '127.0.0.1';
    const url = port
      ? `${protocol}//${subdomain}.${baseHost}:${port}${path}`
      : `${protocol}//${subdomain}.${baseHost}${path}`;
    return url;
  }

  // For production, replace first part of hostname with subdomain
  const parts = hostname.split('.');
  if (parts.length >= 2) {
    parts[0] = subdomain;
    const newHostname = parts.join('.');
    const url = port
      ? `${protocol}//${newHostname}:${port}${path}`
      : `${protocol}//${newHostname}${path}`;
    return url;
  }

  return path;
}

/**
 * Redirect to tenant subdomain
 */
export function redirectToTenant(subdomain: string, path: string = ''): void {
  if (typeof window === 'undefined') {
    return;
  }

  const url = buildTenantUrl(subdomain, path);
  window.location.href = url;
}

/**
 * Check if current request is on a tenant subdomain
 */
export function isTenantSubdomain(): boolean {
  return getTenantFromHost() !== null;
}


