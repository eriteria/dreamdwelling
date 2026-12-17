import Link from "next/link";

const links = [
  { href: "/properties", label: "Homes" },
  { href: "/map", label: "Map" },
  { href: "https://github.com/eriteria/dreamdwelling", label: "Source code" },
];

export default function Footer() {
  return (
    <footer className="bg-gray-800 text-white">
      <div className="container mx-auto px-4 py-10 flex flex-col md:flex-row md:items-center md:justify-between gap-6">
        <div>
          <p className="text-lg font-semibold">DreamDwelling</p>
          <p className="text-gray-400 text-sm">
            A demo project. The homes and people on this site are made up.
          </p>
        </div>
        <nav className="flex gap-6">
          {links.map(({ href, label }) => (
            <Link
              key={href}
              href={href}
              className="text-gray-300 hover:text-white"
            >
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </footer>
  );
}
