import { useState } from "react";
import Head from "next/head";
import Layout from "@/components/Layout";
import PropertyMapMapbox from "@/components/PropertyMapMapbox";
import { usePropertiesMap } from "@/hooks/usePropertiesMap";
import { usePropertyTypes } from "@/hooks/usePropertyTypes";
import { formatPrice } from "@/lib/format";
import { STATUS_COLORS } from "@/lib/statusColors";

export default function MapPage() {
  const propertyTypes = usePropertyTypes();
  const [filters, setFilters] = useState({
    search: "",
    property_type: "",
    min_price: "",
    max_price: "",
    min_bedrooms: "",
    min_bathrooms: "",
  });

  const { properties, loading, error } = usePropertiesMap({ filters });

  const handleFilterChange = (field: string, value: string) => {
    setFilters((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const clearFilters = () => {
    setFilters({
      search: "",
      property_type: "",
      min_price: "",
      max_price: "",
      min_bedrooms: "",
      min_bathrooms: "",
    });
  };

  // Rents are per year, so they are left out of the average
  const salePrices = properties
    .filter((p) => p.listing_type === "sale")
    .map((p) => p.price);
  const averageSalePrice = salePrices.length
    ? Math.round(salePrices.reduce((a, b) => a + b, 0) / salePrices.length)
    : null;

  return (
    <Layout>
      <Head>
        <title>Property Map - DreamDwelling</title>
        <meta
          name="description"
          content="Explore properties on an interactive map"
        />
      </Head>

      <div className="bg-gray-50 dark:bg-gray-900 min-h-screen transition-colors duration-300">
        <div className="container mx-auto px-4 py-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-6 transition-colors duration-300">
            Homes on the map
          </h1>

          {/* Filters Section */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6 mb-6 transition-colors duration-300">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Location
                </label>
                <input
                  type="text"
                  value={filters.search}
                  onChange={(e) =>
                    handleFilterChange("search", e.target.value)
                  }
                  placeholder="City or area"
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Property Type
                </label>
                <select
                  value={filters.property_type}
                  onChange={(e) =>
                    handleFilterChange("property_type", e.target.value)
                  }
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                >
                  <option value="">All Types</option>
                  {propertyTypes.map((type) => (
                    <option key={type.id} value={type.id}>
                      {type.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Min Price
                </label>
                <input
                  type="number"
                  value={filters.min_price}
                  onChange={(e) =>
                    handleFilterChange("min_price", e.target.value)
                  }
                  placeholder="₦0"
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Max Price
                </label>
                <input
                  type="number"
                  value={filters.max_price}
                  onChange={(e) =>
                    handleFilterChange("max_price", e.target.value)
                  }
                  placeholder="No limit"
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Bedrooms
                </label>
                <select
                  value={filters.min_bedrooms}
                  onChange={(e) =>
                    handleFilterChange("min_bedrooms", e.target.value)
                  }
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                >
                  <option value="">Any</option>
                  <option value="1">1+</option>
                  <option value="2">2+</option>
                  <option value="3">3+</option>
                  <option value="4">4+</option>
                  <option value="5">5+</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Bathrooms
                </label>
                <select
                  value={filters.min_bathrooms}
                  onChange={(e) =>
                    handleFilterChange("min_bathrooms", e.target.value)
                  }
                  className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white transition-colors duration-300"
                >
                  <option value="">Any</option>
                  <option value="1">1+</option>
                  <option value="2">2+</option>
                  <option value="3">3+</option>
                  <option value="4">4+</option>
                </select>
              </div>
            </div>

            <div className="flex justify-between items-center mt-4">
              <button
                onClick={clearFilters}
                className="px-4 py-2 text-sm font-medium text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors duration-300"
              >
                Clear Filters
              </button>
              <div className="text-sm text-gray-600 dark:text-gray-400">
                {loading
                  ? "Loading..."
                  : `${properties.length} homes found`}
              </div>
            </div>

          </div>

          {/* Map Section */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden transition-colors duration-300">
            {error ? (
              <div className="p-6">
                <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 px-4 py-3 rounded-md">
                  <p>Error loading properties: {error}</p>
                </div>
              </div>
            ) : loading ? (
              <div
                className="flex justify-center items-center"
                style={{ height: "600px" }}
              >
                <div className="text-gray-600 dark:text-gray-400">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                  Loading map data...
                </div>
              </div>
            ) : properties.length === 0 ? (
              <div
                className="flex justify-center items-center"
                style={{ height: "600px" }}
              >
                <div className="text-center text-gray-600 dark:text-gray-400">
                  <svg
                    className="mx-auto h-12 w-12 mb-4"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"
                    />
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"
                    />
                  </svg>
                  <p>No properties found with the current filters</p>
                  <p className="text-sm mt-2">
                    Try adjusting your search criteria
                  </p>
                </div>
              </div>
            ) : (
              <div style={{ height: "600px" }}>
                <PropertyMapMapbox properties={properties} height="600px" />
              </div>
            )}
          </div>

          {/* What the pin colors mean */}
          <ul className="flex flex-wrap gap-6 mt-4 text-sm text-gray-600 dark:text-gray-400">
            {Object.entries(STATUS_COLORS).map(([status, color]) => (
              <li key={status} className="flex items-center capitalize">
                <span
                  className="w-3 h-3 rounded-full mr-2"
                  style={{ background: color }}
                />
                {status}
              </li>
            ))}
          </ul>

          {/* Property Statistics */}
          {!loading && !error && properties.length > 0 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6 mt-6 transition-colors duration-300">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 transition-colors duration-300">
                Quick Stats
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                    {properties.length}
                  </div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    Homes found
                  </div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600 dark:text-green-400">
                    {averageSalePrice
                      ? formatPrice(averageSalePrice)
                      : "-"}
                  </div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    Average sale price
                  </div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                    {properties.filter((p) => p.status === "available").length}
                  </div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    Available now
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
