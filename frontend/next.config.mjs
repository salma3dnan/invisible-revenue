/** Same-origin proxy for health checks and the interactive identity allowlist. */
const internalApiOrigin = process.env.INTERNAL_API_ORIGIN;
if (internalApiOrigin && internalApiOrigin !== 'http://api:8000' && !/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(internalApiOrigin)) {
  throw new Error('INTERNAL_API_ORIGIN must be the internal Compose or loopback API origin');
}
const api = internalApiOrigin ?? 'http://127.0.0.1:8000';
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // CI captures the authentic foundation page without Next.js development chrome.
  devIndicators: false,
  async headers() {
    const privatePaths = ['/workspace/:path*', '/onboarding', '/login', '/register'];
    return privatePaths.map((source) => ({
      source, headers: [{ key: 'Cache-Control', value: 'private, no-store' },
        { key: 'X-Frame-Options', value: 'DENY' },
        { key: 'Referrer-Policy', value: 'same-origin' }],
    }));
  },
  async rewrites() {

    return [
      { source: '/api/health', destination: api + '/health' },
      { source: '/api/ready', destination: api + '/health/ready' },
      ...['register', 'login', 'logout', 'session', 'organizations'].map((name) => ({
        source: '/api/account/' + name, destination: api + '/identity/' + name,
      })),
      { source: '/api/account/organizations/:id(\\d+)', destination: api + '/identity/organizations/:id' },
    ];
  },
};
export default nextConfig;
