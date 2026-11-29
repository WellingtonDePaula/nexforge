/** @type {import('next').NextConfig} */

// URL do backend Flask. Em desenvolvimento: http://127.0.0.1:5000
// O navegador sempre chama /api/... na mesma origem; o Next encaminha para o backend.
// Isso evita CORS e permite usar os cookies httpOnly do JWT.
const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:5000";

const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${BACKEND_URL}/api/:path*` }];
  },
};

module.exports = nextConfig;
