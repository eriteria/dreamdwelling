/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // A small self-contained server for the Docker image
  output: "standalone",
  images: {
    remotePatterns: [
      { protocol: "http", hostname: "localhost" },
      { protocol: "https", hostname: "images.unsplash.com" },
    ],
  },
};

module.exports = nextConfig;
