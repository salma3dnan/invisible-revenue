/** Same-origin proxy for health checks and the interactive identity allowlist. */
const internalApiOrigin = process.env.INTERNAL_API_ORIGIN;
if (internalApiOrigin && internalApiOrigin !== 'http://api:8000' && !/^http:\/\/127\.0\.0\.1:[0-9]+$/.test(internalApiOrigin)) {
  throw new Error('INTERNAL_API_ORIGIN must be the internal Compose or loopback API origin');
}
const api = internalApiOrigin ?? 'http://127.0.0.1:8000';
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: "standalone",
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
      { source: '/api/financial/:org(\\d+)/:operation(overview|findings|recoveries|runs|records|imports|reports|audit|reconciliation)', destination: api + '/workspace/organizations/:org/:operation' },
      { source: '/api/financial/:org(\\d+)/reports/:report([0-9a-f]{32})', destination: api + '/workspace/organizations/:org/reports/:report' },
      { source: '/api/financial/:org(\\d+)/reports/:report([0-9a-f]{32})/download', destination: api + '/workspace/organizations/:org/reports/:report/download' },
      { source: '/api/financial/:org(\\d+)/findings/:finding([0-9a-f]{64})/:operation(history|transition|assignment|notes|evidence-review|corrections|recoveries)', destination: api + '/workspace/organizations/:org/findings/:finding/:operation' },
      { source: '/api/financial/:org(\\d+)/findings/:finding([0-9a-f]{64})', destination: api + '/workspace/organizations/:org/findings/:finding' },
      { source: '/api/financial/:org(\\d+)/records/:operation(document|related)', destination: api + '/workspace/organizations/:org/records/:operation' },
      { source: '/api/financial/:org(\\d+)/imports/:operation(errors|quality)', destination: api + '/workspace/organizations/:org/imports/:operation' },
      ...['register', 'login', 'logout', 'session', 'organizations'].map((name) => ({
        source: '/api/account/' + name, destination: api + '/identity/' + name,
      })),
      { source: '/api/account/organizations/:id(\\d+)', destination: api + '/identity/organizations/:id' },
    ];
  },
};
export default nextConfig;
