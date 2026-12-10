/** Foundation-only, same-origin read-only health proxy for Compose integration. */
const internalApiOrigin = process.env.INTERNAL_API_ORIGIN;
if (internalApiOrigin && internalApiOrigin !== 'http://api:8000') {
  throw new Error('INTERNAL_API_ORIGIN must be the internal Compose API origin');
}
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    if (!internalApiOrigin) return [];
    return [
      { source: '/api/health', destination: internalApiOrigin + '/health' },
      { source: '/api/ready', destination: internalApiOrigin + '/health/ready' },
    ];
  },
};
export default nextConfig;
